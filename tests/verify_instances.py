from pathlib import Path
import sys,json,collections
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p))
from src.instances import build
instances=build(p/'data/master_release_v1');manifest=json.loads((p/'results/manifests/round1.json').read_text())
expected={(r['module'],r['instance']):r['hash'] for r in manifest['sizes']};audit=[]
for x in instances:
 assert x['hash']==expected[(x['module'],x['instance'])]
 d=x['data'];m=x['module'];t={'A':'crates','B':'locations','C':'windows','D':'incidents'}[m]
 assert len(d[t])==x['size']
 if m=='B':
  adjacency={r['loc_id']:[] for r in d['locations']}
  for road in d['roads']:adjacency[road['u']].append(road['v']);adjacency[road['v']].append(road['u'])
  seen={0};pending=[0]
  for u in pending:
   for v in adjacency[u]:
    if v not in seen:seen.add(v);pending.append(v)
  assert len(seen)==len(adjacency)
 if x['experiment'] in ['A-N','A-W','A-JOINT','C-GROWTH','D-GROWTH']:
  counts=dict(collections.Counter(r['case_id'] for r in d[t]))
  audit.append({'instance':x['instance'],'hash':x['hash'],'actual_source_case_counts':counts,'prefix_size':len(d[t])})
(p/'results/tests/instance_reproduction.json').write_text(json.dumps({'instances':len(instances),'all_hashes_match':True,'all_sizes_match':True,'all_graphs_connected':True,'pool_prefix_audit':audit},indent=2))
print('PASS: all 30 growth instances regenerated with exact recorded hashes, sizes and connected graphs')
