import re, itertools
B=set(open('english.txt').read().lower().split())
def words(fn):
    t=open(fn,encoding='utf-8',errors='ignore').read()
    return [re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower()) for w in t.split() if re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower())]
W={f:words(f) for f in ['article.txt','fulltext.txt','body.txt','words.txt','text_hp.txt','rss_clean.txt']}
def greedy(ds):
    out=[];i=0;prev=0
    while i<len(ds):
        j=i
        while j<len(ds) and int(ds[i:j+1])<=prev: j+=1
        if j>=len(ds): return None
        v=int(ds[i:j+1]); out.append(v); prev=v; i=j+1
    return out
t=open('article.txt').read()
# digit-only numbers in order (excluding example part? include all)
nums=re.findall(r'\d+',t)
print(len(nums), nums[:40])
hits=[]
for i in range(len(nums)):
    for j in range(i+1,len(nums)+1):
        ds=''.join(nums[i:j])
        g=greedy(ds)
        if not g or len(g)!=12: continue
        for f,T in W.items():
            N=len(T)
            if max(g)<=N:
                s=sum(1 for p in g if T[p-1] in B)
                if s==12:
                    print('POSSIBLE',nums[i:j],f,g,[T[p-1] for p in g]); hits.append(1)
                elif s>=10: print('near',s,nums[i:j],f,g)
print('hits',len(hits))
