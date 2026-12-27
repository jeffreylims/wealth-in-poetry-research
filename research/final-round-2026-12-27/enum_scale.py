import re,hashlib,time,itertools
from mnemonic import Mnemonic
WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
lines=open('final-round/blocks.txt').read().split('\n')
def tok(s): return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)*",s)]
W=[]
for b in range(20,29): W+=tok(lines[b])
L=len(W); print('祖父词',L)
t0=time.time(); tot=0; surv=0; wininfo=[]
for S in range(0,L-119):
    blocks=[]
    for i in range(12):
        c=[IDX[W[S+10*i+d]] for d in range(10) if W[S+10*i+d] in IDX]
        if not c: break
        blocks.append(c)
    if len(blocks)<12: continue
    prod=1
    for c in blocks: prod*=len(c)
    tot+=prod
    cs=0
    # 只对前40窗和总量较小时实际校验, 避免测速太久: 这里全量枚举但内联
    for combo in itertools.product(*blocks):
        v=0
        for x in combo: v=(v<<11)|x
        if (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF):
            cs+=1
    surv+=cs
    if S<15 or cs: wininfo.append((S,[len(c) for c in blocks],prod,cs))
    if S%50==0: print(f'S={S} 累计组合{tot:,} 存活{surv} {time.time()-t0:.0f}s',flush=True)
print('=== 总组合 %s checksum存活 %d 用时%.0fs ==='%(format(tot,','),surv,time.time()-t0))
for x in wininfo[:20]: print(x)
