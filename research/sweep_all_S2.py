"""全步长槽位扫（可配进程数）: 对每个 (S, off∈{0,1}) 枚举 12 位数字 → 词槽 →
BIP39 校验和 → BIP44 地址比对。"""
import re, os, sys, math, hashlib, hmac, itertools
from multiprocessing import Pool
import coincurve

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.environ.get('TOKENFILE', 'fulltext.txt')
BIP_LIST = open(os.path.join(HERE, 'english.txt')).read().split()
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
    t = open(os.path.join(HERE, fn)).read()
    return [re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()
            if re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower())]


T = tok(SPEC)
N = len(T)
G = {}


def work(args):
    S, off = args
    opts = []
    for k in range(12):
        b = S * k + off
        o = [BIP_INDEX[T[b + d]] for d in range(10) if b + d < N and T[b + d] in BIP]
        if not o: return (0, 0)
        opts.append(o)
    n = 0; chk = 0; hits = []
    for combo in itertools.product(*opts):
        n += 1
        x = 0
        for i in combo: x = (x << 11) | i
        if (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) != (x & 0xF):
            continue
        chk += 1
        mn = ' '.join(BIP_LIST[i] for i in combo)
        seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
        if addr_bip44(seed) == TARGET:
            hits.append((S, off, mn))
            print('HIT', S, off, mn, flush=True)
    return (n, chk, hits)


if __name__ == '__main__':
    tasks = []
    for S in range(1, 512):
        if 11 * S >= N: break
        for off in (0, 1):
            tasks.append((S, off))
    print(SPEC, N, 'tasks', len(tasks), flush=True)
    tot = 0; chk = 0; hits = 0
    with Pool(int(os.environ.get('NPROC', '8'))) as p:
        for i, r in enumerate(p.imap_unordered(work, tasks, chunksize=1)):
            tot += r[0]; chk += r[1]
            if len(r) > 2 and r[2]: hits += len(r[2])
            if i % 10 == 0:
                print('progress', i, '/', len(tasks), 'combos', tot, 'chk', chk, 'hits', hits, flush=True)
    print('DONE', SPEC, 'combos', tot, 'checksum', chk, 'hits', hits, flush=True)
