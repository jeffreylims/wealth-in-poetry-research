# -*- coding: utf-8 -*-
"""第8轮 B：GPS 槽位框架的「短语优先」全篇穷举。

GPS 法：位置 = 10*i + d_i（i=0..11），即一个 120 词的窗口，每 10 词块取一位。
对每个 (分词, 120 词窗口起点 s)，枚举全部能让 12 个槽位都落在 BIP39 词上的组合，
只保留过 BIP39 校验和的短语，再派生比对目标地址。

这一步此前只在「祖父故事区（词 0–571）」上做过（pathtest.py 得到 6,110 条），
全篇所有窗口 × 六分词 × 两种分词口径从未做过。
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

_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = b'Bitcoin seed'


def tok_split(t):
    return [x for x in (re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', w.lower()) for w in t.split()) if x]


def tok_regex(t):
    return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", t)]


def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + struct.pack('>I', i)
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + struct.pack('>I', i)
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]


def p2pkh(pub, ver=b'\x00'):
    h = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
    payload = ver + h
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


def master(seed):
    I = hmac.new(_G, seed, hashlib.sha512).digest()
    return int.from_bytes(I[:32], 'big'), I[32:]


def addrs_of(seed):
    """返回 {路径: 地址}：master、m/44'/0'/0'/{0,1}/{0,1}"""
    k, c = master(seed)
    out = {}
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    out["master"] = p2pkh(pub)
    kk, cc = k, c
    for i in (0x80000000 + 44, 0x80000000, 0x80000000):
        kk, cc = ckd(kk, cc, i)
    for chg in (0, 1):
        k2, c2 = ckd(kk, cc, chg)
        for idx in (0, 1):
            k3, c3 = ckd(k2, c2, idx)
            p = coincurve.PrivateKey(k3.to_bytes(32, 'big')).public_key.format(compressed=True)
            out[f"44'/0'/0'/{chg}/{idx}"] = p2pkh(p)
    return out


def cksum_ok(idx12):
    x = 0
    for i in idx12:
        x = (x << 11) | i
    return (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (x & 0xF)


RAW = os.path.join(HERE, 'scratch', 'gps_raw.txt')


def enum_worker(job):
    fn, mode, s, T = job
    n = len(T)
    if s + 119 >= n:
        return 0
    slots = []
    for i in range(12):
        c = []
        for d in range(10):
            w = T[s + 10 * i + d]
            if w in BIPIDX:
                c.append((d, BIPIDX[w], w))
        if not c:
            return 0
        slots.append(c)
    # 先做 BIP39 剪枝再拆校验和：按前 11 个词的 11 位值聚合会更快，这里直接枚举
    lines = []
    for combo in itertools.product(*slots):
        idx = [x[1] for x in combo]
        if not cksum_ok(idx):
            continue
        key = ''.join(str(x[0]) for x in combo)
        words = ' '.join(x[2] for x in combo)
        lines.append('%d\t%s\t%s\n' % (words2int(idx), key, words))
    if lines:
        # 并发安全：单次 write 小于 PIPE_BUF，append 原子
        with open(RAW, 'a') as f:
            f.write(''.join(lines))
    return len(lines)


def words2int(idx):
    x = 0
    for i in idx:
        x = (x << 11) | i
    return x


def int2idx(x):
    out = []
    for k in range(11, -1, -1):
        out.append((x >> (11 * k)) & 0x7FF)
    return out


def derive_worker(pack):
    chunks = pack
    hits = []
    for x in chunks:
        idx = int2idx(x)
        mn = ' '.join(BIP[i] for i in idx)
        seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
        try:
            A = addrs_of(seed)
        except Exception:
            continue
        for path, a in A.items():
            if a == TARGET:
                hits.append((mn, path))
    return (len(chunks), hits)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'enum'
    if mode == 'enum':
        jobs = []
        for fn in FILES:
            raw = open(fn).read()
            for tk, f in (('split', tok_split), ('regex', tok_regex)):
                T = f(raw)
                for s in range(0, len(T) - 119):
                    jobs.append((fn, tk, s, T))
        print('windows', len(jobs), flush=True)
        t0 = time.time()
        open(RAW, 'w').close()
        done = 0
        tot = 0
        with Pool(2) as p:
            for c in p.imap_unordered(enum_worker, jobs, chunksize=8):
                done += 1
                tot += c
                if done % 2000 == 0:
                    print('progress', done, '/', len(jobs), 'lines', tot,
                          't', round(time.time() - t0), flush=True)
        print('枚举完成 lines', tot, 't', round(time.time() - t0), flush=True)
        seen = {}
        for l in open(RAW):
            x = l.split('\t')[0]
            if x not in seen:
                seen[x] = l
        with open('scratch/gps_phrases.txt', 'w') as f:
            for x, l in seen.items():
                f.write(l)
        print('唯一合法短语', len(seen), flush=True)
    else:
        xs = [int(l.split('\t')[0]) for l in open('scratch/gps_phrases.txt')]
        print('派生候选', len(xs), flush=True)
        packs = [xs[i:i + 500] for i in range(0, len(xs), 500)]
        t0 = time.time()
        tot = 0
        nhit = 0
        done = 0
        with Pool(2) as p:
            for c, hits in p.imap_unordered(derive_worker, packs):
                tot += c
                done += 1
                if hits:
                    nhit += len(hits)
                    for h in hits:
                        print('HIT', h, flush=True)
                if done % 20 == 0:
                    print('progress', tot, '/', len(xs), 'hits', nhit,
                          't', round(time.time() - t0), flush=True)
        print('DONE', tot, 'hits', nhit, 't', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
