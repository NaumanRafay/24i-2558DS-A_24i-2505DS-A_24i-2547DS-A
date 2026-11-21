def merge_sort(items, before, counts=None):
    counts = counts if counts is not None else {}
    a = list(items)
    width = 1
    while width < len(a):
        out = []
        for lo in range(0, len(a), 2*width):
            mid, hi = min(lo+width,len(a)), min(lo+2*width,len(a))
            i,j = lo,mid
            while i < mid and j < hi:
                counts['comparisons'] = counts.get('comparisons',0)+1
                if before(a[j],a[i]): out.append(a[j]); j+=1
                else: out.append(a[i]); i+=1
            out.extend(a[i:mid]); out.extend(a[j:hi])
        counts['moves'] = counts.get('moves',0)+len(a)
        a=out; width*=2
    return a
