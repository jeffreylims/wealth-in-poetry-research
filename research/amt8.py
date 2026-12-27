# -*- coding: utf-8 -*-
"""第8轮：把"8 位数字"当钥匙片段，穷举剩下 4 位。

假设（复盘 4.3）：结语金额 0.03124630 的 8 位数字（03124630）是 12 位钥匙里
连续的一段，另外 4 位未知。GPS 槽位框架：位置 = 10*i + d_i（i=0..11，120 词窗口）。

对每个 (分词, 120 词窗口起点 s, 8 位片段在 12 槽中的偏移 off, 是否倒序 rev)：
  - 8 个固定位必须都落在 BIP39 词上；
  - 剩下 4 个自由位枚举其全部合法数字（0..9 中该位置是 BIP39 词的那些）；
  - 过 BIP39 校验和 → 派生 BIP44 m/44'/0'/0'/0/0 → 比目标地址。

这是对"金额 8 位数字"这条假设的**封闭穷举**（4 位自由位全展开），不是抽样。
同样的框架顺带跑作者的示范数 21.493021。
"""
import re, os, sys, hashlib, itertools, time, struct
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

# 两个 8 位片段：金额、示范数
SEGS = ['03124630', '21493021']

_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = b'Bitcoin seed'


def tok_split(t):
    return [x for x in (re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', w.lower()) for w in t.split()) if x]


def tok_regex(t):
    return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", t)]


def _ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + struct.pack('>I', i)
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + struct.pack('>I', i)
    I = __import__('hmac').new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]


import hmac


def addr_of(idx12):
    mn = ' '.join(BIP[i] for i in idx12)
    seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
    I = hmac.new(_G, seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    for i in (0x80000000 + 44, 0x80000000, 0x80000000, 0, 0):
        k, c = _ckd(k, c, i)
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    h160 = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
    # base58check
    payload = b'\x00' + h160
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


def cksum_ok(idx12):
    x = 0
    for i in idx12:
        x = (x << 11) | i
    return (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (x & 0xF)


def work(job):
    fn, mode, s, T = job
    n = len(T)
    if s + 119 >= n:
        return (0, 0, None)
    # 每个槽位的合法数字位掩码
    masks = []
    for i in range(12):
        m = 0
        for d in range(10):
            if T[s + 10 * i + d] in BIPIDX:
                m |= (1 << d)
        masks.append(m)
    total = 0
    passd = 0
    hits = []
    for seg in SEGS:
        for rev in (0, 1):
            ds = seg[::-1] if rev else seg
            for off in range(5):
                ok = True
                for j, ch in enumerate(ds):
                    if not (masks[off + j] >> int(ch)) & 1:
                        ok = False
                        break
                if not ok:
                    continue
                free = [i for i in range(12) if not (off <= i < off + 8)]
                choices = []
                for i in free:
                    c = [d for d in range(10) if (masks[i] >> d) & 1]
                    if not c:
                        ok = False
                        break
                    choices.append(c)
                if not ok:
                    continue
                digits = [None] * 12
                for j, ch in enumerate(ds):
                    digits[off + j] = int(ch)
                for combo in itertools.product(*choices):
                    for i, d in zip(free, combo):
                        digits[i] = d
                    total += 1
                    idx = [BIPIDX[T[s + 10 * i + digits[i]]] for i in range(12)]
                    if not cksum_ok(idx):
                        continue
                    passd += 1
                    if addr_of(idx) == TARGET:
                        hits.append((fn, mode, s, seg, rev, off, ''.join(map(str, digits)),
                                     ' '.join(BIP[i] for i in idx)))
    return (total, passd, hits)


def main():
    jobs = []
    for fn in FILES:
        raw = open(fn).read()
        for mode, f in (('split', tok_split), ('regex', tok_regex)):
            T = f(raw)
            for s in range(0, max(0, len(T) - 119)):
                jobs.append((fn, mode, s, T))
    print('jobs', len(jobs), flush=True)
    t0 = time.time()
    tot = pas = 0
    done = 0
    nhit = 0
    with Pool(2) as p:
        for c, d, h in p.imap_unordered(work, jobs, chunksize=8):
            tot += c
            pas += d
            done += 1
            if h:
                nhit += len(h)
                for x in h:
                    print('HIT', x, flush=True)
            if done % 200 == 0:
                print('progress', done, '/', len(jobs), 'cand', tot, 'pass', pas,
                      'hits', nhit, 't', round(time.time() - t0), flush=True)
    print('DONE jobs', done, 'cand', tot, 'pass', pas, 'hits', nhit,
          't', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
