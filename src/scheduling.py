from .ordering import merge_sort

def schedule(windows, baseline=False, prepared=None, instrument=True):
    if len({w['window_id'] for w in windows})!=len(windows): raise ValueError('duplicate window ID')
    if any(w['finish']<=w['start'] for w in windows): raise ValueError('invalid interval')
    counts={}; field='start' if baseline else 'finish'
    ordered=prepared if prepared is not None else merge_sort(windows,lambda a,b:(a[field],a['window_id'])<(b[field],b['window_id']),counts)
    chosen=[]; last=float('-inf')
    for w in ordered:
        if w['start'] >= last: chosen.append(w); last=w['finish']
    counts['windows']=len(windows)
    return {'ids':[w['window_id'] for w in chosen],'count':len(chosen),'value':sum(w.get('value',0) for w in chosen),'counts':counts}
