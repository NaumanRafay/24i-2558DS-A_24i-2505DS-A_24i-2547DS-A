from .ordering import merge_sort

def route(locations, roads, target, blocked=(), baseline=False, source=0, prepared=None, instrument=True):
    adjacency,nodes,precounts=prepared if prepared is not None else prepare_graph(locations,roads,target,blocked,source)
    counts={}
    parent={source:None}; distance={u:float('inf') for u in nodes}; distance[source]=0
    scans=edges=0
    if baseline:
        queue=[source]; head=0
        while head<len(queue):
            u=queue[head]; head+=1
            for v,cost,rid in adjacency[u]:
                edges+=int(instrument)
                if v not in parent: parent[v]=(u,rid); distance[v]=distance[u]+cost; queue.append(v)
    else:
        done=set()
        for _ in nodes:
            u=None
            for v in nodes:
                scans+=int(instrument)
                if v not in done and (u is None or distance[v]<distance[u]): u=v
            if u is None or distance[u]==float('inf'): break
            done.add(u)
            for v,cost,rid in adjacency[u]:
                edges+=int(instrument)
                if distance[u]+cost<distance[v]: distance[v]=distance[u]+cost; parent[v]=(u,rid)
    path=[]; road_ids=[]
    if target in parent:
        u=target
        while u!=source: path.append(u); u,rid=parent[u]; road_ids.append(rid)
        path.append(source); path.reverse(); road_ids.reverse()
    counts.update(candidate_scans=scans,edges=edges,nodes=len(parent))
    return {'status':'OK' if path else 'UNREACHABLE','path':path,'roads':road_ids,'cost':distance[target] if path else None,'reachable':[u for u in nodes if u in parent],'counts':counts}

def prepare_graph(locations,roads,target,blocked=(),source=0):
    if len({r['road_no'] for r in roads})!=len(roads): raise ValueError('duplicate road ID')
    if not set(blocked)<={r['road_no'] for r in roads}: raise ValueError('unknown blocked road')
    penalties={x['loc_id']:x['penalty'] for x in locations}
    if len(penalties)!=len(locations) or source not in penalties or target not in penalties: raise ValueError('invalid location IDs')
    if any(x<0 for x in penalties.values()): raise ValueError('negative penalty')
    adjacency={u:[] for u in penalties}; blocked=set(blocked); counts={}
    for r in roads:
        u,v=r['u'],r['v']
        if u not in adjacency or v not in adjacency or r['minutes']<=0: raise ValueError('invalid road')
        if r['road_no'] in blocked: continue
        adjacency[u].append((v,r['minutes']+penalties[v],r['road_no']))
        adjacency[v].append((u,r['minutes']+penalties[u],r['road_no']))
    for u in adjacency: adjacency[u]=merge_sort(adjacency[u],lambda a,b:a[0]<b[0],counts)
    nodes=merge_sort(list(penalties),lambda a,b:a<b,counts)
    return adjacency,nodes,counts
