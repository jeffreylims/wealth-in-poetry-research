"""按文章自己的规则“每读一位 +10”(p_k = off + 10k + d_k)，
对任意起始位置 off 做全偏移扫描：词槽筛 → BIP39 校验和 → BIP44 地址比对。"""
import re, sys, os, itertools, hashlib, hmac
from multiprocessing import Pool
import coincurve

BIP_LIST = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'english.txt')).read().split()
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

def toks(fn):
    t = open(fn).read()
    return [re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()
            if re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower())]

SPEC = os.environ.get('TOKENFILE', 'article.txt')
STEP = int(os.environ.get('STEP', '10'))
T = toks(os.path.join(os.path.dirname(os.path.abspath(__file__)), SPEC))
N = len(T)

# slot options for every base position: list of valid d's
OPTS = []
for b in range(N):
    OPTS.append([d for d in range(10) if b + d < N and T[b + d] in BIP])


def work(a):
    bases = [a + STEP * k for k in range(12)]
    if bases[-1] + 9 >= N:
        return None
    sets = [OPTS[b] for b in bases]
    if any(not s for s in sets):
        return None
    for combo in itertools.product(*sets):
        idx12 = [BIP_INDEX[T[bases[k] + combo[k]]] for k in range(12)]
        x = 0
        for i in idx12: x = (x << 11) | i
        if (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) != (x & 0xF):
            continue
        mn = ' '.join(BIP_LIST[i] for i in idx12)
        seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
        if addr_bip44(seed) == TARGET:
            return ('HIT', a, mn)
    return ('ok', a, 0)


if __name__ == '__main__':
    offs = list(range(0, N - 11 * STEP - 9))
    print(SPEC, N, 'step', STEP, 'offsets', len(offs), flush=True)
    hits = 0
    with Pool(int(os.environ.get('NPROC', '64'))) as p:
        for i, r in enumerate(p.imap_unordered(work, offs, chunksize=8)):
            if r and r[0] == 'HIT':
                print('HIT', r, flush=True); hits += 1
            if i % 200 == 0:
                print('...', i, flush=True)
    print('DONE hits', hits, flush=True)
