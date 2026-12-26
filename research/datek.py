import re
exec(open('cand2.py').read().split("t=open('article.txt')")[0])
def greedy(ds):
    out=[];i=0;prev=0
    while i<len(ds):
        j=i
        while j<len(ds) and int(ds[i:j+1])<=prev: j+=1
        if j>=len(ds): return None
        v=int(ds[i:j+1]); out.append(v); prev=v; i=j+1
    return out
cands=['20190211153404','20230918172613','1549899244668','1695057973036','20190211','20230918','1549810031','1554745056','743613050269','305026974361','3124630']
for ds in cands:
    g=greedy(ds)
    for f,T in W.items():
        N=len(T)
        if g and len(g)==12 and max(g)<=N:
            print('g',ds,f,sum(1 for p in g if T[p-1] in B),g,[T[p-1] for p in g])
    for s in [ds[:12], ds[-12:]]:
        if len(s)<12: continue
        for f,T in W.items():
            N=len(T)
            for shift in range(-2,3):
                pos=[round(k*N/12)+int(s[k])+shift for k in range(12)]
                if min(pos)>0 and max(pos)<=N:
                    n=sum(1 for p in pos if T[p-1] in B)
                    if n>=10: print('n12',ds,s,f,n)
