"""用 N/12 槽位筛出的全部数字串，过 checksum 后，用更宽的派生路径复核地址。"""
import re, math, hashlib, hmac, sys
import coincurve

bip_list = open('english.txt').read().split()
bip_index = {w: i for i, w in enumerate(bip_list)}
bip = set(bip_list)
TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"

B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

def hash160(b):
    h = hashlib.new('ripemd160')
    h.update(hashlib.sha256(b).digest())
    return h.digest()

def b58check(payload):
    h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(payload + h, 'big')
    out = []
    while n:
        n, r = divmod(n, 58)
        out.append(B58[r])
    for b in payload:
        if b == 0: out.append('1')
        else: break
    return ''.join(reversed(out))

def addr_of_pub(pub, compressed):
    return b58check(b'\x00' + hash160(pub))

_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + i.to_bytes(4, 'big')
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + i.to_bytes(4, 'big')
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]

H = lambda x: 0x80000000 + x

PATHS = []
for a in range(0, 4):
    for ch in range(2):
        for j in range(5):
            PATHS.append((44, a, ch, j))
PATHS += [(49, 0, 0, 0), (84, 0, 0, 0), (86, 0, 0, 0)]
EXTRA_PATHS = [
    [H(0), 0, 0], [0, 0, 0], [0, 0], [H(0), 0], [H(0)], [0],
    [H(44), H(0), H(0), 0, 0, 0],
]

def addrs_matrix(mn):
    seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    km, cm = int.from_bytes(I[:32], 'big'), I[32:]
    out = set()
    # master key directly
    for comp in (True, False):
        k = coincurve.PrivateKey(km.to_bytes(32, 'big'))
        out.add(addr_of_pub(k.public_key.format(compressed=comp), comp))
    # BIP44-ish paths
    for typ, a, ch, j in PATHS:
        k, c = km, cm
        for i in (H(typ), H(a), H(0), ch, j):
            k, c = ckd(k, c, i)
        for comp in (True, False):
            pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=comp)
            out.add(addr_of_pub(pub, comp))
    for p in EXTRA_PATHS:
        k, c = km, cm
        for i in p:
            k, c = ckd(k, c, i)
        for comp in (True, False):
            pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=comp)
            out.add(addr_of_pub(pub, comp))
    return out

def checksum_ok(idx12):
    x = 0
    for i in idx12:
        x = (x << 11) | i
    entropy = x >> 4
    want = x & 0xF
    h = hashlib.sha256(entropy.to_bytes(16, 'big')).digest()[0] >> 4
    return h == want

def toks(fn):
    t = open(fn).read()
    ts = [re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()]
    return [x for x in ts if x]

def sweep(fn, stepmodes):
    T = toks(fn)
    N = len(T)
    found = {}
    for sm, S in stepmodes(N):
        for off in (0, 1):
            sets = []
            ok = True
            for k in range(12):
                b = S * k + off
                c = [d for d in range(10) if b + d < len(T) and T[b + d] in bip]
                if not c:
                    ok = False
                    break
                sets.append(c)
            if not ok:
                continue
            total = math.prod(len(s) for s in sets)
            print(fn, N, sm, S, off, 'slots product', total, 'sets', sets)
            import itertools
            for combo in itertools.product(*sets):
                idx = [bip_index[T[S * k + off + d]] for k, d in enumerate(combo)]
                if checksum_ok(idx):
                    mn = ' '.join(bip_list[i] for i in idx)
                    found.setdefault(mn, (sm, S, off, combo))
    return found

if __name__ == '__main__':
    allm = {}
    for fn in ['fulltext.txt', 'body.txt']:
        modes = lambda N: [('round', round(N / 12)), ('floor', N // 12), ('ceil', -(-N // 12))]
        f = sweep(fn, modes)
        print(fn, 'checksum-pass mnemonics:', len(f))
        allm.update(f)
    print('total unique', len(allm))
    for i, (mn, info) in enumerate(allm.items()):
        A = addrs_matrix(mn)
        if TARGET in A:
            print('HIT!!!', mn, info)
            break
        if i % 100 == 0:
            print('...', i, flush=True)
    else:
        print('done: 0 hit over', len(allm), 'mnemonics, matrix ~', 1)
