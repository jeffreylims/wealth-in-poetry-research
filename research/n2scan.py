import re, itertools, hashlib, sys
from multiprocessing import Pool
import coincurve
import btcderive as B
from scan_step import bip_list, bip_index, bip, checksum_ok, fast_derive, TARGET

def toks(fn):
    t = open(fn).read()
    return [x for x in (re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()) if x]

FILES = ['fulltext.txt','article.txt','text_hp.txt','body.txt','words.txt','rss_clean.txt']
TD = {fn: toks(fn) for fn in FILES}
N2s = [2561, 2547, 2542, 2530, 2639, 2717]

def addr_of(idx12):
    m = ' '.join(bip_list[i] for i in idx12)
    seed = B.mnemonic_to_seed(m, '')
    k = fast_derive(seed)
    return B.addr_p2pkh(coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True))

def gen():
    for fn in FILES:
        T = TD[fn]; N = len(T)
        for n2 in N2s:
            for nm, f in [('floor', lambda k: (k*n2)//12), ('round', lambda k: round(k*n2/12)), ('ceil', lambda k: -(-k*n2//12))]:
                for sh in (-2,-1,0,1,2):
                    bases=[f(k)+sh for k in range(12)]
                    if min(bases)<0 or max(bases)+9>=N: continue
                    sets=[[d for d in range(10) if T[bases[k]+d] in bip] for k in range(12)]
                    if any(not s for s in sets): continue
                    prod=1
                    for s in sets: prod*=len(s)
                    if prod>3000000: continue
                    yield (fn,n2,nm,sh,bases,sets)

def work(args):
    fn,n2,nm,sh,bases,sets=args
    T=TD[fn]; n=chk=0; hits=[]
    for combo in itertools.product(*sets):
        n+=1
        idx=[bip_index[T[bases[k]+d]] for k,d in enumerate(combo)]
        if not checksum_ok(idx): continue
        chk+=1
        if addr_of(idx)==TARGET:
            hits.append((fn,n2,nm,sh,' '.join(bip_list[i] for i in idx)))
            print('HIT',hits[-1],flush=True)
    return n,chk,len(hits)

if __name__=='__main__':
    tasks=list(gen())
    print('tasks',len(tasks),flush=True)
    tot=chk=hits=0
    with Pool(8) as p:
        for i,r in enumerate(p.imap_unordered(work,tasks,chunksize=1)):
            tot+=r[0]; chk+=r[1]; hits+=r[2]
            if i%20==0: print('progress',i,'/',len(tasks),'combos',tot,'chk',chk,'hits',hits,flush=True)
    print('DONE combos',tot,'chk',chk,'hits',hits,flush=True)
