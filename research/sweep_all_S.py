"""全步长槽位扫：对每个 (S, off)，枚举 12 个数字位（每位 0-9），
取 BIP39 词 → BIP39 校验和 → BIP44 地址比对。多进程。"""
import re, os, sys, math, hashlib, hmac, itertools
from multiprocessing import Pool
import coincurve

SPEC = os.environ.get('TOKENFILE', 'fulltext.txt')
BIP_LIST = open(os.path.dirname(os.path.abspath(__file__)) + '/english.txt').read().split()
BIP_INDEX = {w: i for i, w in enumerate(BIP_LIST)}
BIP = set(BIP_LIST)
TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
H = lambda x: 0x80000000 + x

def hash160(b):
    h = hashlib.new('ripemd160'); h.update(hashlib.sha256(b).digest()); return h.digest()

def b58check(payload):
    h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(payload + h, 'big'); out = []
    while n:
        n, r = divmod(n, 58); out.append(B58[r])
    for b in payload:
        if b == 0: out.append('1')
        else: break
    return ''.join(reversed(out))

def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + i.to_bytes(4, 'big')
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + i.to_bytes(4, 'big')
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]

def addr_bip44(seed):
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    for i in (H(44), H(0), H(0), 0, 0):
        k, c = ckd(k, c, i)
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    return b58check(b'\x00' + hash160(pub))

def tok(fn):
    t = open(fn).read()
    return [re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()
            if re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower())]

T = tok(SPEC)
N = len(T)

def cuts():
    out = []
    for S in range(1, 512):
        if 11 * S >= N: break
        for off in (0, 1):
            opts = []
            ok = True
            for k in range(12):
                b = S * k + off
                o = [BIP_INDEX[T[b + d]] for d in range(10) if b + d < N and T[b + d] in BIP]
                if not o: ok = False; break
                opts.append(o)
            if ok: out.append((S, off, opts, math.prod(len(o) for o in opts)))
    return out

def work(args):
    S, off, opts, cnt = args
    hits = []
    for combo in itertools.product(*opts):
        x = 0
        for i in combo: x = (x << 11) | i
        ent = x >> 4; want = x & 0xF
        if (hashlib.sha256(ent.to_bytes(16, 'big')).digest()[0] >> 4) != want:
            continue
        mn = ' '.join(BIP_LIST[i] for i in combo)
        seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
        if addr_bip44(seed) == TARGET:
            hits.append((S, off, mn))
    return hits

if __name__ == '__main__':
    cs = cuts()
    print(SPEC, N, 'cuts', len(cs), 'combos', sum(c[3] for c in cs), flush=True)
    with Pool(64) as p:
        for r in p.imap_unordered(work, cs, chunksize=1):
            if r: print('HIT', r, flush=True)
    print('DONE', flush=True)
