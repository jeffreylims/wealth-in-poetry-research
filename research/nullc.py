import re
bip=set(open('english.txt').read().split())
t=open('article.txt').read()
words=[w.strip('.,;:!?()"\'“”—-–[]') for w in t.split()]
words=[w for w in words if w and re.search(r'[A-Za-z]',w)]

def try_stream(s, n):
    # DP: parse s into exactly 12 bip words
    L=len(s)
    # dp[i] = set of counts reachable ending at i
    from functools import lru_cache
    maxlen=max(len(w) for w in bip)
    dp=[set() for _ in range(L+1)]
    dp[0].add(0)
    for i in range(L):
        if not dp[i]: continue
        for l in range(1,min(maxlen,L-i)+1):
            w=s[i:i+l]
            if w in bip:
                for c in dp[i]:
                    if c<12: dp[i+l].add(c+1)
    out=[]
    for i,cs in enumerate(dp):
        if 12 in cs:
            # backtrack to get start
            out.append(i)
    return out

hits=[]
for n in range(1,11):
    stream=''.join((w[n-1].lower() if len(w)>=n else '') for w in words)
    res=try_stream(stream,n)
    if res:
        print('n=',n,'hits endings:',len(res))
        # reconstruct one
        for end in res[:3]:
            # backtrack
            cur=end; parts=[]
            from functools import lru_cache
            maxlen=max(len(w) for w in bip)
            # simple backward: find chain
            # build memo
            ok={(0,0)}
            L=len(stream)
            dp=[set() for _ in range(L+1)]; dp[0].add(0)
            for i in range(L):
                if dp[i]:
                    for l in range(1,min(maxlen,L-i)+1):
                        if stream[i:i+l] in bip:
                            for c in dp[i]:
                                if c<12: dp[i+l].add(c+1)
            # backtrack
            pos=end; cnt=12; resw=[]
            while cnt>0:
                found=False
                for l in range(1,min(maxlen,pos)+1):
                    if stream[pos-l:pos] in bip and (cnt-1) in dp[pos-l]:
                        resw.append(stream[pos-l:pos]); pos-=l; cnt-=1; found=True; break
                if not found: break
            print('   ', ' '.join(reversed(resw)))
