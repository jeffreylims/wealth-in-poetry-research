# -*- coding: utf-8 -*-
"""等步长（N 词一取）法 —— 被 scan_step.py 漏掉的两件事一起补：
  1) 只用了 words.txt 一种分词，其余 6 种没跑；
  2) 只跑了 off ∈ {0,1}，而 1-based 位置映射的正确对齐是 off = -1（位置 p -> 索引 p-1）。

口径：位置 = S*k + d（S 步长，d∈0..9 为单位数字），索引 = S*k + d + off。
覆盖 S=10..220（S<10 时 12 个块互相重叠，组合空间不可穷尽；S>220 时块放不进正文），off ∈ {-1,0,1}。
"""
import re, os, sys, hashlib, hmac, itertools, struct, time
import coincurve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)

TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"
BIP = open('english.txt').read().split()
BIPIDX = {w: i for i, w in enumerate(BIP)}
BIPSET = set(BIP)
FILES = ['article.txt', 'body.txt', 'fulltext.txt', 'text_hp.txt',
         'words.txt', 'rss_clean.txt', 'body_apos.txt']
CAP = 300_000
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


def bip44_addr(idx12):
    phrase = ' '.join(BIP[i] for i in idx12)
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


def run(streams):
    skipped = []
    tested = 0
    derived = 0
    t0 = time.time()
    for sname, T in streams:
        N = len(T)
        for S in range(10, 221):
            for off in (-1, 0, 1):
                slots = []
                ok = True
                for k in range(12):
                    base = S * k + off
                    cand = [i for i in range(base, base + 10) if 0 <= i < N and T[i] in BIPSET]
                    if not cand:
                        ok = False
                        break
                    slots.append([(i, BIPIDX[T[i]]) for i in cand])
                if not ok:
                    continue
                prod = 1
                for c in slots:
                    prod *= len(c)
                if prod > CAP:
                    skipped.append((sname, S, off, prod))
                    continue
                for combo in itertools.product(*slots):
                    tested += 1
                    idx = [x[1] for x in combo]
                    if not cksum_ok(idx):
                        continue
                    derived += 1
                    if bip44_addr(idx) == TARGET:
                        print('HIT', sname, 'S', S, 'off', off,
                              [x[0] for x in combo], ' '.join(BIP[i] for i in idx), flush=True)
                        return ('HIT', sname, S, off)
        print('stream done', sname, 'tested', tested, 'derived', derived,
              't', round(time.time() - t0), flush=True)
    print('跳过(prod>CAP)组合数', len(skipped), flush=True)
    for s in skipped[:20]:
        print('   skip', s, flush=True)
    return ('DONE', tested, derived, len(skipped))


def main():
    streams = []
    for fn in FILES:
        raw = open(fn).read()
        streams.append((fn + ':ts', ts(raw)))
        streams.append((fn + ':tr', tr(raw)))
    streams.append(('orig2019:ts', ts(open('orig2019.txt').read())))
    print('词流数', len(streams), 'CAP', CAP, flush=True)
    print(run(streams), flush=True)


if __name__ == '__main__':
    main()
