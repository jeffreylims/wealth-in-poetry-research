import sys, itertools
import coincurve
import btcderive as B
from scan_step import bip_list, bip_index, bip, checksum_ok, fast_derive, TARGET
words = open('words.txt').read().split()
if sys.argv[3]=='r': words = words[::-1]
N=len(words)

def addr_of(idx12):
    m=' '.join(bip_list[i] for i in idx12)
    seed=B.mnemonic_to_seed(m,'')
    k=fast_derive(seed)
    return B.addr_p2pkh(coincurve.PrivateKey(k.to_bytes(32,'big')).public_key.format(compressed=True))

lo,hi=int(sys.argv[1]),int(sys.argv[2])
tot=0;chk=0
for S in range(lo,hi+1):
    for off in (0,1):
        ws=[];ok=True
        for k in range(12):
            base=S*k+off
            c=[i for i in range(base,min(base+10,N)) if words[i] in bip]
            if not c: ok=False;break
            ws.append(c)
        if not ok: continue
        for combo in itertools.product(*ws):
            tot+=1
            idx12=[bip_index[words[p]] for p in combo]
            # 原文顺序 + 反序 都试
            for seq in (idx12, idx12[::-1]):
                if not checksum_ok(seq): continue
                chk+=1
                if addr_of(seq)==TARGET:
                    print('HIT', S, off, combo); print(' '.join(bip_list[i] for i in seq)); sys.exit(0)
print('done',lo,hi,tot,chk)
