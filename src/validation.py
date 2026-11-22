def validate(case):
    meta=case['cases'][0]; cid=meta['case_id']
    def need(ok,message):
        if not ok: raise ValueError(cid+': '+message)
    keys={'crates':'crate_id','locations':'loc_id','roads':'road_no','windows':'window_id','incidents':'alarm_id'}
    for table,key in keys.items():
        rows=case[table]; need(len({r[key] for r in rows})==len(rows),'duplicate '+table)
        need(all(r['case_id']==cid for r in rows),'case join '+table)
    locs={r['loc_id'] for r in case['locations']}; roads={r['road_no'] for r in case['roads']}
    need(0 in locs,'missing HQ')
    need(all(meta['target_'+str(i)] in locs for i in range(3)),'target reference')
    need(meta['capacity']>=0,'capacity')
    need(all(r['weight']>0 and r['value']>=0 and 0<=r['cat']<=4 for r in case['crates']),'crate range')
    need(all(r['u'] in locs and r['v'] in locs and r['u']!=r['v'] and r['minutes']>0 for r in case['roads']),'road reference/cost')
    need(all(r['penalty']>=0 for r in case['locations']),'penalty')
    need(all(r['road_no'] in roads for r in case['waves']),'wave reference')
    labels=sorted({r['wave_no'] for r in case['waves']})
    need(bool(labels) and labels==list(range(labels[0],labels[0]+len(labels))),'wave labels')
    need(all(r['finish']>r['start'] for r in case['windows']),'window')
    need(all(1<=r['priority']<=10 and r['tick']>=0 for r in case['incidents']),'alarm')
    return True

def check_outputs(case,result):
    a,b,c,d=result['load'],result['route'],result['schedule'],result['alarms']
    crates={r['crate_id']:r for r in case['crates']}
    assert len(set(a['ids']))==len(a['ids'])
    assert all(i in crates for i in a['ids'])
    assert sum(crates[i]['weight'] for i in a['ids'])==a['weight']<=case['cases'][0]['capacity']
    assert sum(crates[i]['value'] for i in a['ids'])==a['value']
    if 'objective' in a: assert a['objective']==a['value']
    roads={r['road_no']:r for r in case['roads']}; penalties={r['loc_id']:r['penalty'] for r in case['locations']}
    if b['path']:
        assert b['path'][0]==0 and b['path'][-1]==result['target']
        cost=0
        for u,v,rid in zip(b['path'],b['path'][1:],b['roads']):
            road=roads[rid]; assert rid not in result['blocked'] and {u,v}=={road['u'],road['v']}
            cost+=road['minutes']+penalties[v]
        assert len(b['roads'])==len(b['path'])-1 and cost==b['cost']
    else: assert b['cost'] is None and not a['ids']
    windows={w['window_id']:w for w in case['windows']}; chosen=[windows[i] for i in c['ids']]
    assert len(set(c['ids']))==c['count']==len(chosen)
    assert all(x['finish']<=y['start'] for x,y in zip(chosen,chosen[1:]))
    assert all((i+result['day'])%5 for i in c['ids'])
    remaining={x['alarm_id']:x for x in case['incidents']}; previous=-1
    for entry in d['trace']:
        tick=entry['service_tick']; assert tick>previous; previous=tick
        a=remaining.pop(entry['alarm_id']); assert tick>=a['tick']
        key=lambda x:(-x['priority'],x['tick'],x['alarm_id'])
        assert all(key(a)<=key(other) for other in remaining.values() if other['tick']<=tick)
    assert not remaining
    return True
