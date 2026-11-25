from pathlib import Path
import shutil,subprocess,tempfile,json,sys
p=Path(__file__).resolve().parents[1]
mutations=[('scheduling.py',"w['start'] >= last","w['start'] > last",'test_touching'),('inventory.py',"range(capacity,c['weight']-1,-1)","range(c['weight'],capacity+1)",'test_single_item_not_reused'),('routes.py',"r['minutes']+penalties[v]","r['minutes']+penalties[u]",'test_destination_penalty'),('emergency_queue.py',"(a['tick'],a['alarm_id'])<(b['tick'],b['alarm_id'])","(a['tick'],-a['alarm_id'])<(b['tick'],-b['alarm_id'])",'test_alarm_tie')]
results=[]
for file,old,new,test in mutations:
 with tempfile.TemporaryDirectory(prefix='lifeline_mutant_') as temp:
  root=Path(temp)
  shutil.copytree(p/'src',root/'src',ignore=shutil.ignore_patterns('__pycache__'))
  shutil.copytree(p/'tests',root/'tests',ignore=shutil.ignore_patterns('__pycache__'))
  f=root/'src'/file;source=f.read_text();assert old in source;f.write_text(source.replace(old,new))
  command=[sys.executable,'-m','unittest','tests.test_core.CoreTests.'+test,'-v']
  r=subprocess.run(command,cwd=root,capture_output=True,text=True)
  killed=r.returncode!=0 and 'AssertionError' in r.stderr
  results.append({'module':file,'before':old,'after':new,'test':test,'command':command,'returncode':r.returncode,'killed':killed,'output':r.stdout+r.stderr})
  print(file,'KILLED' if killed else 'SURVIVED')
assert all(x['killed'] for x in results)
(p/'results/tests/fault_injection.json').write_text(json.dumps(results,indent=2))
r=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=p,capture_output=True,text=True)
(p/'results/tests/unit_tests.txt').write_text(r.stdout+r.stderr)
assert r.returncode==0
