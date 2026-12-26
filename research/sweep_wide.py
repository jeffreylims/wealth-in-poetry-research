"""全步长槽位扫 + 宽派生矩阵（压缩/非压缩、BIP44 变体、master）。"""
import os, hashlib, hmac, itertools
from multiprocessing import Pool
import coincurve
import sweep_all_S2 as M

BIP_LIST = M.BIP_LIST; BIP_INDEX = M.BIP_INDEX; BIP = M.BIP
TARGET = M.TARGET
B58 = M.B58
_N = M._N
H = M.H
hash160 = M.hash160
b58check = M.b58check
ckd = M.ckd


def addrs_for(mn):
    seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    km, cm = int.from_bytes(I[:32], 'big'), I[32:]
    out = set()
    specs = [
        ([H(44), H(0), H(0), 0, 0], (True, False)),
        ([H(44), H(0), H(0), 0, 1], (True,)),
        ([H(44), H(0), H(0), 1, 0], (True,)),
        ([H(44), H(1), H(0), 0, 0], (True,)),
        ([0], (True, False)),
        ([], (True, False)),
    ]
    for path, comps in specs:
        k, c = km, cm
        for i in path:
            k, c = ckd(k, c, i)
        for comp in comps:
            pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=comp)
            out.add(b58check(b'\x00' + hash160(pub)))
    return out


def work(args):
    S, off = args
    opts = []
    for k in range(12):
        b = S * k + off
        o = [BIP_INDEX[M.T[b + d]] for d in range(10) if b + d < M.N and M.T[b + d] in BIP]
        if not o:
            return (0, 0, [])
        opts.append(o)
    n = chk = 0
    hits = []
    for combo in itertools.product(*opts):
        n += 1
        x = 0
        for i in combo: x = (x << 11) | i
        if (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) != (x & 0xF):
            continue
        chk += 1
        mn = ' '.join(BIP_LIST[i] for i in combo)
        if TARGET in addrs_for(mn):
            hits.append((S, off, mn))
            print('HIT', S, off, mn, flush=True)
    return (n, chk, hits)


def build_tasks():
    tasks = []
    T = M.T; N = M.N
    for S in range(1, 512):
        if 11 * S >= N: break
        for off in (0, 1):
            prod = 1; ok = True
            for k in range(12):
                b = S * k + off
                c = sum(1 for d in range(10) if b + d < N and T[b + d] in BIP)
                if c == 0: ok = False; break
                prod *= c
            if ok and prod <= int(os.environ.get('MAXPROD', '2000000')):
                tasks.append((S, off))
    return tasks


if __name__ == '__main__':
    tasks = build_tasks()
    print(M.SPEC, M.N, 'tasks', len(tasks), flush=True)
    tot = chk = 0; hits = 0
    with Pool(int(os.environ.get('NPROC', '8'))) as p:
        for i, r in enumerate(p.imap_unordered(work, tasks, chunksize=1)):
            tot += r[0]; chk += r[1]
            if r[2]: hits += len(r[2])
            if i % 10 == 0:
                print('progress', i, '/', len(tasks), 'combos', tot, 'chk', chk, 'hits', hits, flush=True)
    print('DONE', M.SPEC, 'combos', tot, 'checksum', chk, 'hits', hits, flush=True)
