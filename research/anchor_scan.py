import re, itertools, hashlib, sys
import coincurve
import btcderive as B
from scan_step import bip_list, bip_index, bip, checksum_ok, fast_derive, TARGET

body = open('body.txt').read()
toks = re.findall(r'[a-z]+', body.lower())
N = len(toks)

def addr_of(idx12):
    m = ' '.join(bip_list[i] for i in idx12)
    seed = B.mnemonic_to_seed(m, '')
    k = fast_derive(seed)
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    return B.addr_p2pkh(pub)

sents = [s for s in re.split(r'(?<=[.!?])\s+', body) if s.strip()]
starts = []
acc = 0
for s in sents:
    starts.append(acc); acc += len(re.findall(r'[a-z]+', s.lower()))
paras = [p for p in body.split('\n') if p.strip()]
acc = 0
for p in paras:
    starts.append(acc); acc += len(re.findall(r'[a-z]+', p.lower()))
starts = sorted(set(starts))
print('anchor count', len(starts), 'N', N)

tot = 0; chk = 0
i0,i1=int(sys.argv[1]),int(sys.argv[2])
for S in (209, 211):
    for a in starts[i0:i1]:
        ws = []
        ok = True
        for k in range(12):
            base = a + S * k
            c = [i for i in range(base, min(base + 10, N)) if toks[i] in bip]
            if not c or base + 9 >= N:
                ok = False; break
            ws.append(c)
        if not ok:
            continue
        for combo in itertools.product(*ws):
            tot += 1
            idx12 = [bip_index[toks[p]] for p in combo]
            if not checksum_ok(idx12):
                continue
            chk += 1
            if addr_of(idx12) == TARGET:
                print('HIT', S, a, combo)
                print(' '.join(bip_list[i] for i in idx12))
                sys.exit(0)
print('done total', tot, 'checksum', chk)
