import re,hashlib,itertools,time,json
from multiprocessing import Pool
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator,Bip44,Bip44Coins,Bip44Changes
WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
T='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
lines=open('final-round/blocks.txt').read().split('\n')
import os
KEEPNUM=os.environ.get('NUM')=='1'
PAT=(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)*" if KEEPNUM else r"[A-Za-z]+(?:['’][A-Za-z]+)*")
def tok(s): return [w.lower() for w in re.findall(PAT,s)]
def corpus(a,b):
    w=[]
    for k in range(a,b+1): w+=tok(lines[k])
    return w

def gen_phrases(W, mode):
    L=len(W)
    if mode=='w120':
        for S in range(0,L-119):
            blocks=[]
            for i in range(12):
                c=[IDX[W[S+10*i+d]] for d in range(10) if W[S+10*i+d] in IDX]
                if not c: break
                blocks.append(c)
            if len(blocks)<12: continue
            for combo in itertools.product(*blocks):
                v=0
                for x in combo: v=(v<<11)|x
                if (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF):
                    yield S,'120',combo
    else: # 全长比例 N/12, 每槽基准 round(iN/12), d=0..9
        N=L
        blocks=[]
        for i in range(12):
            base=round(i*N/12)
            c=[IDX[W[base+d]] for d in range(10) if base+d<N and W[base+d] in IDX]
            if not c: break
            blocks.append(c)
        if len(blocks)==12:
            for combo in itertools.product(*blocks):
                v=0
                for x in combo: v=(v<<11)|x
                if (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF):
                    yield 0,f'N{N}',combo

def work(args):
    S,tag,combo=args
    ph=' '.join(WL[x] for x in combo)
    try: sd=Bip39SeedGenerator(ph).Generate('')
    except: return None
    root=Bip44.FromSeed(sd,Bip44Coins.BITCOIN).Purpose().Coin().Account(0)
    for chg,en in ((0,Bip44Changes.CHAIN_EXT),(1,Bip44Changes.CHAIN_INT)):
        c=root.Change(en)
        for i in range(12):
            if c.AddressIndex(i).PublicKey().ToAddress()==T:
                return (S,tag,chg,i,ph)
    return None

if __name__=='__main__':
    jobs=[]
    meta=[]
    dig='d1num' if KEEPNUM else 'd0alpha'
    W=corpus(20,28); print(dig,'词数',len(W),flush=True)
    for mode in ('w120','fullN'):
        n0=len(jobs)
        for S,tag,combo in gen_phrases(W,mode):
            jobs.append((S,tag,dig,combo))
        print(f'{dig} {mode}: {len(jobs)-n0} checksum短语',flush=True)
    # work 需要 dig; 打包
    t0=time.time(); hits=[]; done=0
    with Pool(2) as p:
        for r in p.imap_unordered(work,[(S,tag,c) for S,tag,d,c in jobs],chunksize=64):
            done+=1
            if r:
                S,tag,chg,i,ph=r; hits.append(r)
                print('!!! HIT',r,flush=True)
            if done%2000==0: print(f'派生 {done}/{len(jobs)} {time.time()-t0:.0f}s hits={len(hits)}',flush=True)
    print(f'=== DONE 短语{done} 命中{len(hits)} 用时{time.time()-t0:.0f}s ===')
    json.dump(hits,open('final-round/grandpa_enum_hits.json','w'))
