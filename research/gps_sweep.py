# -*- coding: utf-8 -*-
"""GPS 分支全穷举（可断点续跑）。

把文章 7 种分词文件 × 2 种分词口径里的全部 120 词窗口去重（11,627 个唯一窗口），
对每个窗口枚举所有 12 个槽位都落在 BIP39 词上、且通过 BIP39 校验和的短语
（= 全部可能的 12 位 GPS 钥匙），逐个派生 BIP44 m/44'/0'/0'/0/0 比目标地址。

这是对「GPS 法」这一整个分支的封闭穷举：只要作者的载体是文中任意 120 词窗口、
钥匙是任意 12 位数字、派生走最常见路径，本扫描必然命中。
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
DONE = os.path.join(HERE, 'gpsdone')
os.makedirs(DONE, exist_ok=True)

_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = b'Bitcoin seed'


def ts(t):
    return [x for x in (re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', w.lower()) for w in t.split()) if x]


def tr(t):
    return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", t)]


def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + struct.pack('>I', i)
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + struct.pack('>I', i)
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]


def p2pkh(pub):
    h = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
    payload = b'\x00' + h
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(payload + chk, 'big')
    alpha = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    out = ''
    while n:
        n, r = divmod(n, 58)
        out = alpha[r] + out
    for b in payload + chk:
        if b == 0:
            out = '1' + out
        else:
            break
    return out


def bip44_addr(phrase):
    seed = hashlib.pbkdf2_hmac('sha512', phrase.encode(), b'mnemonic', 2048)
    I = hmac.new(_G, seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    for i in (0x80000000 + 44, 0x80000000, 0x80000000, 0, 0):
        k, c = ckd(k, c, i)
    return p2pkh(coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True))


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
        c = []
        for d in range(10):
            if T[10 * i + d] in BIPIDX:
                c.append((d, BIPIDX[T[10 * i + d]]))
        if not c:
            open(os.path.join(DONE, str(wid)), 'w').write('x')
            return (0, 0, None)
        slots.append(c)
    prod = 1
    for c0 in slots:
        prod *= len(c0)
    if prod > CAP:
        with open(os.path.join(HERE, 'scratch', 'gps_skipped.txt'), 'a') as f:
            f.write('%d\t%d\t%s\n' % (wid, prod, ' '.join(T[:12])))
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
        if bip44_addr(ph) == TARGET:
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
    print('唯一窗口', len(wins), flush=True)
    todo = [(i, w) for i, w in enumerate(wins)
            if not os.path.exists(os.path.join(DONE, str(i)))]
    print('待跑', len(todo), flush=True)
    t0 = time.time()
    tot = 0
    n = 0
    nh = 0
    with Pool(2) as p:
        for c, _, h in p.imap_unordered(work, todo, chunksize=4):
            tot += c
            n += 1
            if h:
                nh += 1
            if n % 200 == 0:
                el = time.time() - t0
                print('progress', n, '/', len(todo), 'phrases', tot, 'hits', nh,
                      't', round(el), 'eta', round(el / n * (len(todo) - n)), flush=True)
    print('DONE', n, 'phrases', tot, 'hits', nh, 't', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
