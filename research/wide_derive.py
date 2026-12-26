"""阶段2：对落盘的校验和幸存者做宽派生（多种路径/压缩格式）。"""
import os, sys, hashlib, hmac
from multiprocessing import Pool
import coincurve
import sweep_all_S2 as M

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
        ([H(44), H(2), H(0), 0, 0], (True,)),
        ([H(49), H(0), H(0), 0, 0], (True,)),
        ([H(49), H(1), H(0), 0, 0], (True,)),
        ([H(84), H(0), H(0), 0, 0], (True,)),
        ([H(84), H(1), H(0), 0, 0], (True,)),
        ([H(86), H(0), H(0), 0, 0], (True,)),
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


def work(lines):
    h = []
    for mn in lines:
        if TARGET in addrs_for(mn):
            h.append(mn)
            print('HIT', mn, flush=True)
    return (len(lines), h)


if __name__ == '__main__':
    fn = sys.argv[1]
    lines = [l.strip() for l in open(fn) if l.strip()]
    print('loading', fn, len(lines), flush=True)
    CH = 2000
    chunks = [lines[i:i + CH] for i in range(0, len(lines), CH)]
    done = 0; hits = 0
    with Pool(int(os.environ.get('NPROC', '8'))) as p:
        for i, (n, h) in enumerate(p.imap_unordered(work, chunks, chunksize=1)):
            done += n; hits += len(h)
            if i % 5 == 0:
                print('progress', done, '/', len(lines), 'hits', hits, flush=True)
    print('DONE', fn, len(lines), 'hits', hits, flush=True)
