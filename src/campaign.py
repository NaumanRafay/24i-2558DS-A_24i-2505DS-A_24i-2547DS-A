from copy import deepcopy
from .inventory import load
from .routes import route
from .scheduling import schedule
from .emergency_queue import release
from .validation import validate,check_outputs

CASES=['1-06','1-13','1-26','1-33','2-40','6-17','2-48','4-47']

def world(base,day):
    if day not in range(1,8): raise ValueError('day must be 1..7')
    c=deepcopy(base)
    labels=sorted({r['wave_no'] for r in c['waves']})
    requested={2:0,3:1,4:2,5:3}.get(day)
    blocked={r['road_no'] for r in c['waves'] if day>=6 or requested is not None and r['wave_no']==labels[requested%len(labels)]}
    for r in c['roads']:
        if day==2: r['minutes']=(3*r['minutes']+1)//2
    for r in c['locations']:
        if day==4 and r['penalty']>=2: r['penalty']*=2
    category={2:3,3:0,5:2}.get(day)
    for r in c['crates']:
        if r['cat']==category: r['value']*=3 if day==5 else 2
    if day in (2,5):
        c['incidents'].append({'alarm_id':max((a['alarm_id'] for a in c['incidents']),default=0)+1,'tick':0,'priority':9 if day==2 else 10})
    c['windows']=[w for w in c['windows'] if (w['window_id']+day)%5]
    target=c['cases'][0]['target_'+str((day-1)%3)]
    return c,blocked,target,dict(enumerate(labels))

def run_day(base,day,baseline=False):
    validate(base)
    c,blocked,target,mapping=world(base,day)
    b=route(c['locations'],c['roads'],target,blocked,baseline)
    a=load(c['crates'],c['cases'][0]['capacity'],baseline) if day<7 and b['path'] else {'ids':[],'weight':0,'value':0,'counts':{},'status':'SKIPPED'}
    result={'case_id':base['cases'][0]['case_id'],'release':'master_release_v1','day':day,'baseline':baseline,'target':target,'blocked':sorted(blocked),'wave_mapping':mapping,'route':b,'load':a,'schedule':schedule(c['windows'],baseline),'alarms':release(c['incidents'],baseline)}
    check_outputs(c,result); result['invariants']='PASS'
    result['input']=c
    return result
