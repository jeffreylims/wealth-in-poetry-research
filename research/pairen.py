import re, os
B=set(open('english.txt').read().lower().split())
FILES=['article.txt','fulltext.txt','body.txt','words.txt','text_hp.txt','rss_clean.txt']
W={}
for f in FILES:
    if os.path.exists(f):
        W[f]=[re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower()) for w in open(f,encoding='utf-8',errors='ignore').read().split()]
        W[f]=[w for w in W[f] if w]
def greedy(ds):
    out=[];i=0;prev=0
    while i<len(ds):
        j=i
        while j<len(ds) and int(ds[i:j+1])<=prev: j+=1
        if j>=len(ds): return None
        v=int(ds[i:j+1]); out.append(v); prev=v; i=j+1
    return out
def okpos(fn,pos):
    T=W[fn]; N=len(T)
    if len(pos)!=12: return 0
    if min(pos)<1 or max(pos)>N: return 0
    return sum(1 for p in pos if T[p-1] in B)
nums=['97','1930','2000','1920','40','10','18','221','206','50','2018','300','7','2020','1606','1877','1880','2','2009','269182225457086100113136','388906770044','21493021','3124630','74361','3050269','2019','2018','11','2015','1998','2004','245','269','16','309','1998','14']
best=[]
for a in nums:
    for b in nums:
        ds=a+b
        g=greedy(ds)
        if g and len(g)==12:
            for f in W:
                s=okpos(f,g)
                if s>=8: best.append(('greedy',a,b,f,s,g))
        if len(ds)>=12:
            d=ds[:12]
            for f,T in W.items():
                N=len(T)
                for shift in range(-2,3):
                    pos=[round(k*N/12)+int(d[k])+shift for k in range(12)]
                    s=okpos(f,pos)
                    if s>=10: best.append(('n12',a,b,f,s,pos))
best.sort(key=lambda x:-x[4])
for x in best[:15]: print(x)
print('done',len(best))
