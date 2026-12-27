# 独立交叉: 祖父双口径全部BIP39合法短语, BIP44/49/84 x ext/change x idx0-5,
# 统一比对公钥 hash160(覆盖"公钥对但地址版本/编码不同"), 而非只比编码字符串。
import re,hashlib,itertools,time,importlib.util
from multiprocessing import Pool
from mnemonic import Mnemonic
from bip_utils import (Bip39SeedGenerator,Bip44,Bip49,Bip84,Bip44Coins,Bip49Coins,Bip84Coins,Bip44Changes)
spec=importlib.util.spec_from_file_location("orc","final-round/intel/pr56_tools_oracle.py")
orc=importlib.util.module_from_spec(spec)
try: spec.loader.exec_module(orc)
except Exception as e: print('oracle load warn',e)
TARGET='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
TH=orc.h160_of_address(TARGET) if hasattr(orc,'h160_of_address') else None
if TH is None:
    import base58; TH=base58.b58decode_check(TARGET)[1:]
print('target h160 =',TH.hex())
WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
lines=open('final-round/blocks.txt').read().split('\n')
def corpus(keepnum):
    pat=r"[A-Za-z0-9]+(?:['’][A-Za-z]+)*" if keepnum else r"[A-Za-z]+(?:['’][A-Za-z]+)*"
    w=[]
    for k in range(20,29): w+=[x.lower() for x in re.findall(pat,lines[k])]
    return w
def phrases(W):
    L=len(W); out=[]
    for S in range(0,L-119):
        blk=[]
        for i in range(12):
            c=[IDX[W[S+10*i+d]] for d in range(10) if W[S+10*i+d] in IDX]
            if not c: break
            blk.append(c)
        if len(blk)<12: continue
        for combo in itertools.product(*blk):
            v=0
            for x in combo: v=(v<<11)|x
            if (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF):
                out.append((S,' '.join(WL[x] for x in combo)))
    return out
JOBS=[]
for kn in (False,True):
    W=corpus(kn); ps=phrases(W)
    print(('num' if kn else 'alpha'),len(W),'词',len(ps),'短语',flush=True)
    JOBS+=ps
print('总短语',len(JOBS))
def h160_pub(pub):
    return hashlib.new('ripemd160',hashlib.sha256(pub).digest()).digest()
def work(job):
    S,ph=job
    sd=Bip39SeedGenerator(ph).Generate('')
    builders=[(44,Bip44.FromSeed(sd,Bip44Coins.BITCOIN)),
              (49,Bip49.FromSeed(sd,Bip49Coins.BITCOIN)),
              (84,Bip84.FromSeed(sd,Bip84Coins.BITCOIN))]
    for pur,root in builders:
        try: acct=root.Purpose().Coin().Account(0)
        except Exception: continue
        for chg in (Bip44Changes.CHAIN_EXT,Bip44Changes.CHAIN_INT):
            try: ch=acct.Change(chg)
            except Exception: continue
            for i in range(6):
                try: pub=ch.AddressIndex(i).PublicKey().RawCompressed().ToBytes()
                except Exception: continue
                if h160_pub(pub)==TH:
                    return (S,ph,pur,int(chg),i)
    return None
if __name__=='__main__':
    t0=time.time(); hits=[]; n=0
    with Pool(2) as p:
        for r in p.imap_unordered(work,JOBS,chunksize=32):
            n+=1
            if r: print('!!! HIT',r,flush=True); hits.append(r)
            if n%4000==0: print(f'{n}/{len(JOBS)} {time.time()-t0:.0f}s hits={len(hits)}',flush=True)
    print(f'=== CROSS DONE {n}短语x3目的x2链x6idx hash160 命中{len(hits)} {time.time()-t0:.0f}s ===')
