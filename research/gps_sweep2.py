# -*- coding: utf-8 -*-
"""GPS 分支第二遍：同一批合法短语，换 6 组派生路径。

第一遍只跑了 BIP44 m/44'/0'/0'/0/0（压缩），0 命中。
本遍覆盖第一遍没覆盖的常见老钱包路径：
  1) 44'/0'/0'/0/1      压缩（收款链第 2 个地址）
  2) 44'/0'/0'/1/0      压缩（找零链）
  3) 44'/0'/0'/0/0      非压缩公钥（老 Bitcoin Core 风格）
  4) master             压缩
  5) master             非压缩
  6) Electrum m/0/0     压缩
  7) Electrum m/0/0     非压缩

有断点标记（gpsdone2/），随时可续跑。
"""
import re, os, sys, hashlib, hmac, itertools, time, struct
from multiprocessing import Pool
import coincurve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)

TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"
BIP = open('english.txt').read().split()
BIPIDX = {w: i for i, w in enumerate(BIP)}
FILES = ['article.txt', 'body.txt', 'fulltext.txt', 'text_hp.txt',
         'words.txt', 'rss_clean.txt', 'body_apos.txt']
CAP = 200000
DONE = os.path.join(HERE, 'gpsdone2')
os.makedirs(DONE, exist_ok=True)

_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = b'Bitcoin seed'
ALPHA = b'123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def ts(t):
    return [x for x in (re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', w.lower()) for w in t.split()) if x]


def tr(t):
    return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", t)]


def ckd(k, c, i, comp=True):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + struct.pack('>I', i)
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + struct.pack('>I', i)
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]


def addr(pub):
    h = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
    payload = b'\x00' + h
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    raw = payload + chk
    n = int.from_bytes(raw, 'big')
    out = bytearray()
    while n:
        n, r = divmod(n, 58)
        out.append(ALPHA[r])
    out.reverse()
    z = 0
    for b in raw:
        if b == 0:
            z += 1
        else:
            break
    return (b'1' * z + bytes(out)).decode()


def pub(k, comp):
    return coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=comp)


def targets(seed):
    I = hmac.new(_G, seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    out = [addr(pub(k, True)), addr(pub(k, False))]          # master 压缩/非压缩
    # Electrum m/0/0
    k0, c0 = ckd(k, c, 0)
    ke, ce = ckd(k0, c0, 0)
    out.append(addr(pub(ke, True)))
    out.append(addr(pub(ke, False)))
    # BIP44 账户 0
    a, ac = k, c
    for i in (0x80000000 + 44, 0x80000000, 0x80000000):
        a, ac = ckd(a, ac, i)
    ch, cc = ckd(a, ac, 0)
    for idx in (0, 1):
        kk, _ = ckd(ch, cc, idx)
        out.append(addr(pub(kk, True)))
    zw, zc = ckd(a, ac, 1)
    kz, _ = ckd(zw, zc, 0)
    out.append(addr(pub(kz, True)))
    return out


def cksum_ok(idx):
    x = 0
    for i in idx:
        x = (x << 11) | i
    return (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (x & 0xF)


def work(item):
    wid, T = item
    if os.path.exists(os.path.join(DONE, str(wid))):
        return (0, 0, None)
    slots = []
    for i in range(12):
        cc = []
        for d in range(10):
            if T[10 * i + d] in BIPIDX:
                cc.append((d, BIPIDX[T[10 * i + d]]))
        if not cc:
            open(os.path.join(DONE, str(wid)), 'w').write('x')
            return (0, 0, None)
        slots.append(cc)
    prod = 1
    for s0 in slots:
        prod *= len(s0)
    if prod > CAP:
        open(os.path.join(DONE, str(wid)), 'w').write('skip')
        return (0, 0, None)
    tot = 0
    hit = None
    for combo in itertools.product(*slots):
        idx = [x[1] for x in combo]
        if not cksum_ok(idx):
            continue
        tot += 1
        ph = ' '.join(BIP[i] for i in idx)
        seed = hashlib.pbkdf2_hmac('sha512', ph.encode(), b'mnemonic', 2048)
        if TARGET in targets(seed):
            hit = (wid, ''.join(str(x[0]) for x in combo), ph)
            print('HIT', hit, flush=True)
    open(os.path.join(DONE, str(wid)), 'w').write('x')
    return (tot, 1, hit)


def main():
    seen = {}
    for fn in FILES:
        raw = open(fn).read()
        for f in (ts, tr):
            T = f(raw)
            for s in range(0, len(T) - 119):
                w = T[s:s + 120]
                k = hashlib.blake2b(' '.join(w).encode(), digest_size=8).digest()
                if k not in seen:
                    seen[k] = w
    wins = list(seen.values())
    todo = [(i, w) for i, w in enumerate(wins)
            if not os.path.exists(os.path.join(DONE, str(i)))]
    print('唯一窗口', len(wins), '待跑', len(todo), flush=True)
    t0 = time.time()
    tot = n = nh = 0
    with Pool(2) as p:
        for c, _, h in p.imap_unordered(work, todo, chunksize=2):
            tot += c
            n += 1
            if h:
                nh += 1
            if n % 100 == 0:
                el = time.time() - t0
                print('progress', n, '/', len(todo), 'phrases', tot, 'hits', nh,
                      't', round(el), 'eta', round(el / n * (len(todo) - n)), flush=True)
    print('DONE', n, 'phrases', tot, 'hits', nh, 't', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
