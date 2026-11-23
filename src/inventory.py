from .ordering import merge_sort

def load(crates, capacity, baseline=False, prepared=None, instrument=True):
    if type(capacity) is not int or capacity < 0: raise ValueError('capacity must be a nonnegative integer')
    if len({c['crate_id'] for c in crates}) != len(crates): raise ValueError('duplicate crate ID')
    if any(type(c['weight']) is not int or c['weight']<=0 or type(c['value']) is not int or c['value']<0 for c in crates): raise ValueError('invalid weight/value')
    counts={}
    def ratio(a,b):
        x,y=a['value']*b['weight'],b['value']*a['weight']
        return x>y or x==y and a['crate_id']<b['crate_id']
    ordered=prepared if prepared is not None else merge_sort(crates,ratio if baseline else lambda a,b:a['crate_id']<b['crate_id'],counts)
    chosen=[]
    if baseline:
        remaining=capacity
        for c in ordered:
            if c['weight']<=remaining: chosen.append(c); remaining-=c['weight']
        counts['items']=len(ordered)
    else:
        if len(ordered)*(capacity+1)>512*1024*1024: raise MemoryError('decision table exceeds 512 MiB budget')
        dp=[0]*(capacity+1); decisions=[]; transitions=0
        for c in ordered:
            take=bytearray(capacity+1)
            for w in range(capacity,c['weight']-1,-1):
                transitions+=int(instrument)
                value=dp[w-c['weight']]+c['value']
                if value>dp[w]: dp[w]=value; take[w]=1
            decisions.append(take)
        w=capacity
        for i in range(len(ordered)-1,-1,-1):
            if decisions[i][w]: chosen.append(ordered[i]); w-=ordered[i]['weight']
        chosen.reverse()
        counts.update(transitions=transitions,reconstruction=len(ordered))
    return {'ids':[c['crate_id'] for c in chosen], 'weight':sum(c['weight'] for c in chosen),'value':sum(c['value'] for c in chosen),'counts':counts, 'objective':sum(c['value'] for c in chosen) if baseline else dp[-1]}
