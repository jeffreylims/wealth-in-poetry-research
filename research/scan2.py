import sys, re, itertools, hashlib
import coincurve
import btcderive as B
bip_list = open('english.txt').read().split()
bip_index = {w:i for i,w in enumerate(bip_list)}
bip = set(bip_list)
txt = open('mpp/python_script/text.txt').read()
toks = [re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower()) for w in txt.split()]
toks = [t for t in toks if t]
N = len(toks)
TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"

from scan_step import checksum_ok, fast_derive

def addr_of(idx12):
    m = ' '.join(bip_list[i] for i in idx12)
    seed = B.mnemonic_to_seed(m, '')
    k = fast_derive(seed)
    pub = coincurve.PrivateKey(k.to_bytes(32,'big')).public_key.format(compressed=True)
    return B.addr_p2pkh(pub)

lo, hi = int(sys.argv[1]), int(sys.argv[2])
tot=0; chk=0
for S in range(lo, hi+1):
    for off in (0,1):
        ws=[]; ok=True
        for k in range(12):
            base=S*k+off
            c=[i for i in range(base,min(base+10,N)) if toks[i] in bip]
            if not c: ok=False; break
            ws.append(c)
        if not ok: continue
        for combo in itertools.product(*ws):
            tot+=1
            idx12=[bip_index[toks[p]] for p in combo]
            if not checksum_ok(idx12): continue
            chk+=1
            if addr_of(idx12)==TARGET:
                print('HIT',S,off,combo); print(' '.join(bip_list[i] for i in idx12)); sys.exit(0)
print('done',lo,hi,tot,chk)
