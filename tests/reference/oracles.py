from itertools import combinations

def cargo(items,W):
    return max((sum(c['value'] for c in subset) for n in range(len(items)+1) for subset in combinations(items,n) if sum(c['weight'] for c in subset)<=W),default=0)

def windows(items):
    best=0
    for n in range(len(items)+1):
        for subset in combinations(items,n):
            s=sorted(subset,key=lambda x:x['start'])
            if all(a['finish']<=b['start'] for a,b in zip(s,s[1:])): best=max(best,n)
    return best

def alarms(items):
    left=list(items); result=[]; t=0
    while left:
        available=[a for a in left if a['tick']<=t]
        if not available: t=min(a['tick'] for a in left);continue
        a=min(available,key=lambda a:(-a['priority'],a['tick'],a['alarm_id']))
        result.append((t,a['alarm_id']));left.remove(a);t+=1
    return result

def distances(locations,roads,source=0):
    p={x['loc_id']:x['penalty'] for x in locations}; d={u:float('inf') for u in p}; d[source]=0
    for _ in range(len(p)-1):
        for r in roads:
            for u,v in [(r['u'],r['v']),(r['v'],r['u'])]: d[v]=min(d[v],d[u]+r['minutes']+p[v])
    return d
