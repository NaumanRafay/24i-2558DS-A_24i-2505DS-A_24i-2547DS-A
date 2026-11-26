import csv,json,time,statistics,subprocess,sys,platform,hashlib,multiprocessing as mp,tracemalloc,os
from pathlib import Path
from datetime import datetime,timezone,timedelta
from .ordering import merge_sort
from .inventory import load
from .routes import route,prepare_graph
from .scheduling import schedule
from .emergency_queue import release
from .instances import build,digest

NAMES={'A':['LifelineCapacityDP','LifelineRatioGreedy'],'B':['LifelineArrayDijkstra','LifelineAscendingBFS'],'C':['LifelineFinishFirst','LifelineStartFirst'],'D':['LifelinePriorityBuckets','LifelinePendingScan']}
FIELDS='module experiment algorithm instance size size2 time_s time_iqr_s ops mem_bytes status note'.split()

def prepare(module,d,baseline):
    counts={}
    if module=='B':return prepare_graph(d['locations'],d['roads'],d['target'])
    if module=='A':
        def ratio(a,b):
            x,y=a['value']*b['weight'],b['value']*a['weight']
            return x>y or x==y and a['crate_id']<b['crate_id']
        return merge_sort(d['crates'],ratio if baseline else lambda a,b:a['crate_id']<b['crate_id'],counts),counts
    if module=='C':
        field='start' if baseline else 'finish'
        return merge_sort(d['windows'],lambda a,b:(a[field],a['window_id'])<(b[field],b['window_id']),counts),counts
    return merge_sort(d['incidents'],lambda a,b:(a['tick'],a['alarm_id'])<(b['tick'],b['alarm_id']),counts),counts

def solve(module,d,baseline,prepared,instrument=False):
    if module=='A':return load(d['crates'],d['capacity'],baseline,prepared[0],instrument)
    if module=='B':return route(d['locations'],d['roads'],d['target'],baseline=baseline,prepared=prepared,instrument=instrument)
    if module=='C':return schedule(d['windows'],baseline,prepared[0],instrument)
    return release(d['incidents'],baseline,prepared[0],instrument)

def check(module,d,r):
    if module=='A':
        by={a['crate_id']:a for a in d['crates']};assert len(r['ids'])==len(set(r['ids']))
        assert r['weight']==sum(by[i]['weight'] for i in r['ids'])<=d['capacity']
        assert r['value']==r['objective']==sum(by[i]['value'] for i in r['ids'])
    elif module=='C':
        by={a['window_id']:a for a in d['windows']};a=[by[i] for i in r['ids']]
        assert len(set(r['ids']))==r['count'];assert all(x['finish']<=y['start'] for x,y in zip(a,a[1:]))
    elif module=='D':
        assert len(r['trace'])==len(d['incidents']);assert len({a['alarm_id'] for a in r['trace']})==len(d['incidents'])
        assert all(a['waiting_ticks']>=0 for a in r['trace'])
    else:
        by={a['road_no']:a for a in d['roads']};pen={a['loc_id']:a['penalty'] for a in d['locations']}
        if r['path']:
            assert r['path'][0]==0 and r['path'][-1]==d['target']
            assert r['cost']==sum(by[rid]['minutes']+pen[v] for v,rid in zip(r['path'][1:],r['roads']))
            assert all({u,v}=={by[rid]['u'],by[rid]['v']} for u,v,rid in zip(r['path'],r['path'][1:],r['roads']))

def worker(conn,instance,baseline):
    try:
        module,d=instance['module'],instance['data'];conn.send('READY')
        pre=[];times=[];signatures=[]
        for repeat in range(6):
            start=time.perf_counter_ns();prepared=prepare(module,d,baseline);pretime=(time.perf_counter_ns()-start)/1e9
            conn.send('START');start=time.perf_counter_ns();r=solve(module,d,baseline,prepared);elapsed=(time.perf_counter_ns()-start)/1e9;conn.send('STOP')
            check(module,d,r)
            if repeat:times.append(elapsed);pre.append(pretime)
            signatures.append(digest({k:v for k,v in r.items() if k!='counts'}))
        assert len(set(signatures))==1
        r=solve(module,d,baseline,prepared,True);counts=r['counts']
        tracemalloc.start();mem_result=solve(module,d,baseline,prepared);_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        tracemalloc.start();memory_prepared=prepare(module,d,baseline);_,prepeak=tracemalloc.get_traced_memory();tracemalloc.stop()
        quality={k:v for k,v in r.items() if k not in ['counts','trace']}
        if module=='D':quality.update(trace_hash=digest(r['trace']),mean_wait=statistics.mean([a['waiting_ticks'] for a in r['trace']]) if r['trace'] else 0)
        conn.send({'status':'OK','times':times,'pre':pre,'counts':counts,'pre_counts':prepared[2] if module=='B' else prepared[1],'mem':peak,'pre_mem':prepeak,'quality':quality,'output_hash':signatures[-1]})
    except Exception as e:conn.send({'status':'FAIL','error':repr(e)})
    finally:conn.close()

def execute(instance,baseline):
    parent,child=mp.Pipe();process=mp.Process(target=worker,args=(child,instance,baseline));process.start();child.close();deadline=time.monotonic()+300
    result=None
    while time.monotonic()<deadline:
        if parent.poll(.1):
            try:message=parent.recv()
            except EOFError:break
            if isinstance(message,dict):result=message;break
            deadline=time.monotonic()+300
        if not process.is_alive() and not parent.poll():break
    if result is None:result={'status':'DNF' if process.is_alive() else 'FAIL','error':'300-second watchdog or worker exited'}
    if process.is_alive():process.terminate()
    process.join();parent.close();return result

def run(directory='data/master_release_v1',output='results'):
    root=Path.cwd();log=root/'prediction_log.md'
    commit=subprocess.check_output(['git','log','-1','--format=%H','--','prediction_log.md'],text=True).strip()
    committed=subprocess.check_output(['git','show',commit+':prediction_log.md'])
    if not log.read_bytes().startswith(committed):raise RuntimeError('Prediction log must exactly match its committed version before this round')
    out=Path(output)
    if (out/'results.csv').exists(): raise FileExistsError('Use a new output directory; original measurements are preserved')
    out.mkdir(parents=True,exist_ok=True);manifest=out/'manifests';manifest.mkdir(exist_ok=True)
    instances=build(directory)
    stamp=datetime.now(timezone(timedelta(hours=5))).isoformat()
    source={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'src').glob('*.py')}
    environment={'started':stamp,'prediction_commit':commit,'prediction_sha256':hashlib.sha256(committed).hexdigest(),'python':sys.version,'platform':platform.platform(),'processor':platform.processor(),'seed':62,'timer':'perf_counter_ns','memory':'tracemalloc incremental Python peak beyond preloaded input','gc':'enabled, default Python policy','single_thread':True,'counter_method':'separate operation pass; timing increments add zero when instrumentation disabled (small residual branch/arithmetic overhead)','source_hashes':source,'sizes':[{k:v for k,v in x.items() if k!='data'} for x in instances]}
    try:environment['hardware']=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@{CPU=(Get-CimInstance Win32_Processor).Name;RAM=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory}|ConvertTo-Json"],text=True))
    except Exception:environment['hardware']='unavailable'
    (manifest/'round1.json').write_text(json.dumps(environment,indent=2))
    summaries=[];raw=[];details=[]
    for index,x in enumerate(instances):
        pair={}
        for baseline in ([False,True] if index%2==0 else [True,False]):
            name=NAMES[x['module']][int(baseline)];r=execute(x,baseline);pair[baseline]=r
            print(x['instance'],name,r['status'],flush=True)
            detail={'instance':x['instance'],'experiment':x['experiment'],'module':x['module'],'algorithm':name,**r};details.append(detail)
            if r['status']=='OK':
                q=statistics.quantiles(r['times'],n=4,method='inclusive');iqr=q[2]-q[0]
                summary={k:x[k] for k in ['module','experiment','instance','size','size2']};summary.update(algorithm=name,median_s=statistics.median(r['times']),iqr_s=iqr,preprocessing_s=statistics.median(r['pre']),mem_bytes=r['mem'],pre_mem_bytes=r['pre_mem'],ops=r['counts'][('transitions' if x['module']=='A' and not baseline else 'items' if x['module']=='A' else 'candidate_scans' if x['module']=='B' and not baseline else 'edges' if x['module']=='B' else 'windows' if x['module']=='C' else 'checks')])
                summaries.append(summary)
                for repeat,t in enumerate(r['times'],1):raw.append(dict(module=x['module'],experiment=x['experiment'],algorithm=name,instance=x['instance'],size=x['size'],size2=x['size2'],time_s=t,time_iqr_s=iqr,ops=summary['ops'],mem_bytes=r['mem'],status='OK',note=f'repeat={repeat}; prediction={commit}; hash={x["hash"]}; counters/memory separate passes'))
            else:raw.append(dict(module=x['module'],experiment=x['experiment'],algorithm=name,instance=x['instance'],size=x['size'],size2=x['size2'],time_s='',time_iqr_s='',ops='',mem_bytes='',status=r['status'],note=r.get('error','')))
        if all(pair[b]['status']=='OK' for b in [False,True]):
            a,b=pair[False]['quality'],pair[True]['quality']
            if x['module']=='A':assert a['value']>=b['value']
            if x['module']=='B' and a['cost'] is not None:assert a['cost']<=b['cost']
            if x['module']=='C':assert a['count']>=b['count']
            if x['module']=='D':assert a['trace_hash']==b['trace_hash']
        (out/'measurement_details.json').write_text(json.dumps(details,indent=2))
        for file,rows,fields in [('results.csv',raw,FIELDS),('summaries.csv',summaries,list(summaries[0]) if summaries else [])]:
            if fields:
                with (out/file).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    return len(raw)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',default='data/master_release_v1')
    parser.add_argument('--output',default='results_rerun')
    args=parser.parse_args();run(args.data,args.output)
