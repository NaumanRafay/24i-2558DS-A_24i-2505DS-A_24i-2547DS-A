import random,hashlib,json
from .data_loader import metadata,load_cases

def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build(directory):
    meta=metadata(directory)
    pool_ids=[]; total={'crates':0,'windows':0,'incidents':0}
    for row in meta:
        pool_ids.append(row['case_id'])
        if len(pool_ids)==40: break
    cases=load_cases(directory,pool_ids)
    pools={t:[] for t in total}; sources=[]; last_tick=-1
    for i,cid in enumerate(pool_ids):
        c=cases[cid]; sources.append(cid)
        for t,key in [('crates','crate_id'),('windows','window_id'),('incidents','alarm_id')]:
            rows=sorted(c[t],key=lambda r:(r.get('tick',0),r[key]))
            shift=last_tick+1-min(r['tick'] for r in rows) if t=='incidents' else 0
            for row in rows:
                r=dict(row);r[key]=len(pools[t])+1
                if t=='windows':r['start']+=1440*i;r['finish']+=1440*i
                if t=='incidents':r['tick']+=shift
                pools[t].append(r)
            if t=='incidents':last_tick=max(r['tick'] for r in pools[t])
        if len(pools['crates'])>=1024 and len(pools['windows'])>=4096 and len(pools['incidents'])>=4096:break
    # Continue consecutive master cases when early small cases do not fill the pool.
    if any(len(pools[t])<n for t,n in [('crates',1024),('windows',4096),('incidents',4096)]):
        return build_larger(directory,meta)
    return assemble(pools,sources)

def build_larger(directory,meta):
    pool_ids=[r['case_id'] for r in meta[:60]]
    cases=load_cases(directory,pool_ids)
    pools={t:[] for t in ['crates','windows','incidents']};last=-1;sources=[]
    for i,cid in enumerate(pool_ids):
        c=cases[cid];sources.append(cid)
        for t,key in [('crates','crate_id'),('windows','window_id'),('incidents','alarm_id')]:
            rows=sorted(c[t],key=lambda r:(r.get('tick',0),r[key]));shift=last+1-min(r['tick'] for r in rows) if t=='incidents' else 0
            for row in rows:
                r=dict(row);r[key]=len(pools[t])+1
                if t=='windows':r['start']+=1440*i;r['finish']+=1440*i
                if t=='incidents':r['tick']+=shift
                pools[t].append(r)
            if t=='incidents':last=max(r['tick'] for r in pools[t])
        if len(pools['crates'])>=1024 and len(pools['windows'])>=4096 and len(pools['incidents'])>=4096:break
    return assemble(pools,sources)

def assemble(pools,sources):
    instances=[]
    def add(module,experiment,size,size2,data):
        instances.append({'module':module,'experiment':experiment,'instance':experiment+'-'+str(size),'size':size,'size2':size2,'data':data,'hash':digest(data),'pool_sources':sources if experiment in ['A-N','A-W','A-JOINT','C-GROWTH','D-GROWTH'] else []})
    for n in [64,128,256,512,1024]:
        crates=pools['crates'][:n];add('A','A-N',n,256,{'crates':crates,'capacity':256})
        W=max(1,sum(r['weight'] for r in crates)*4//10);add('A','A-JOINT',n,W,{'crates':crates,'capacity':W})
    for W in [32,64,128,256,512]:add('A','A-W',512,W,{'crates':pools['crates'][:512],'capacity':W});instances[-1]['instance']='A-W-'+str(W)
    for n in [256,512,1024,2048,4096]:
        add('C','C-GROWTH',n,'',{'windows':pools['windows'][:n]})
        alarms=pools['incidents'][:n];add('D','D-GROWTH',n,max(r['tick'] for r in alarms)+1,{'incidents':alarms})
    for V in [128,256,512,1024,2048]:
        rng=random.Random(62+V);pairs={(rng.randrange(v),v) for v in range(1,V)}
        while len(pairs)<3*V//2:
            a,b=sorted(rng.sample(range(V),2));pairs.add((a,b))
        loc=[{'loc_id':i,'penalty':0 if i==0 else rng.choice([0,1,2,4,6])} for i in range(V)]
        roads=[{'road_no':i,'u':u,'v':v,'minutes':rng.randint(1,60)} for i,(u,v) in enumerate(sorted(pairs))]
        add('B','B-GROWTH',V,len(roads),{'locations':loc,'roads':roads,'target':V-1})
    return instances
