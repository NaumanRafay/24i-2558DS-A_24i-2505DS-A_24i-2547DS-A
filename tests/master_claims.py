from pathlib import Path
import sys,json
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p))
from src.data_loader import load_cases,metadata,sample
from src.inventory import load
from src.scheduling import schedule
from src.validation import validate
ids=sample(metadata(p/'data/master_release_v1'),'S',20)
cases=load_cases(p/'data/master_release_v1',ids);results=[]
for cid,c in cases.items():
 validate(c);a=load(c['crates'],c['cases'][0]['capacity']);w=schedule(c['windows']);claim=c['claims'][0]
 assert a['value']==claim['cargo_opt'] and w['count']==claim['window_count_opt'],cid
 results.append({'case_id':cid,'cargo_value':a['value'],'window_count':w['count'],'claims_match':True})
(p/'results/tests/master_claims.json').write_text(json.dumps(results,indent=2));print('PASS: 20 tier-S cases, 40 stored objective claims')
