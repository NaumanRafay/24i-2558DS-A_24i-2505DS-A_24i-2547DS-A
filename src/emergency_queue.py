from .ordering import merge_sort

def release(alarms, baseline=False, prepared=None, instrument=True):
    if len({a['alarm_id'] for a in alarms})!=len(alarms): raise ValueError('duplicate alarm ID')
    if any(not 1<=a['priority']<=10 or a['tick']<0 for a in alarms): raise ValueError('invalid alarm')
    counts={}; arrivals=prepared if prepared is not None else merge_sort(alarms,lambda a,b:(a['tick'],a['alarm_id'])<(b['tick'],b['alarm_id']),counts)
    buckets=[[] for _ in range(11)]; heads=[0]*11; pending=[]; trace=[]
    i=t=backlog=maximum=0; checks=shifts=0
    while i<len(arrivals) or backlog:
        if backlog==0 and i<len(arrivals): t=max(t,arrivals[i]['tick'])
        while i<len(arrivals) and arrivals[i]['tick']<=t:
            a=arrivals[i]
            if baseline: pending.append(a)
            else: buckets[a['priority']].append(a)
            i+=1; backlog+=1
        maximum=max(maximum,backlog)
        if baseline:
            best=0
            for j in range(1,len(pending)):
                checks+=int(instrument)
                if (-pending[j]['priority'],pending[j]['tick'],pending[j]['alarm_id'])<(-pending[best]['priority'],pending[best]['tick'],pending[best]['alarm_id']): best=j
            shifts+=(len(pending)-best-1)*int(instrument); a=pending.pop(best)
        else:
            for priority in range(10,0,-1):
                checks+=int(instrument)
                if heads[priority]<len(buckets[priority]):
                    a=buckets[priority][heads[priority]]; heads[priority]+=1; break
        trace.append({'service_tick':t,'alarm_id':a['alarm_id'],'arrival_tick':a['tick'],'priority':a['priority'],'waiting_ticks':t-a['tick']})
        backlog-=1; t+=1
    counts.update(checks=checks,shifts=shifts,enqueues=i,dequeues=len(trace))
    return {'trace':trace,'max_backlog':maximum,'counts':counts}
