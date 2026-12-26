"""阶段1：枚举给定分词的等步长槽位组合，把通过校验和的助记词写入文件。"""
import os, sys, itertools, hashlib
from multiprocessing import Pool
import sweep_all_S2 as M

OUT = os.environ.get('OUT', M.SPEC + '.survivors.txt')


def work(args):
    S, off = args
    opts = []
    for k in range(12):
        b = S * k + off
        o = [M.BIP_INDEX[M.T[b + d]] for d in range(10)
             if b + d < M.N and M.T[b + d] in M.BIP]
        if not o:
            return (0, 0, 0, [])
        opts.append(o)
    n = chk = 0
    out = []
    for combo in itertools.product(*opts):
        n += 1
        x = 0
        for i in combo:
            x = (x << 11) | i
        if (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) != (x & 0xF):
            continue
        chk += 1
        out.append(' '.join(M.BIP_LIST[i] for i in combo))
    return (S, n, chk, out)


if __name__ == '__main__':
    tasks = []
    T = M.T; N = M.N
    MAXPROD = int(os.environ.get('MAXPROD', '2000000'))
    for S in range(1, 512):
        if 11 * S >= N:
            break
        for off in (0, 1):
            prod = 1; ok = True
            for k in range(12):
                b = S * k + off
                c = sum(1 for d in range(10) if b + d < N and T[b + d] in M.BIP)
                if c == 0:
                    ok = False; break
                prod *= c
            if ok and prod <= MAXPROD:
                tasks.append((S, off))
    print(M.SPEC, N, 'tasks', len(tasks), flush=True)
    tot = chk = 0
    with open(OUT, 'w') as f, Pool(int(os.environ.get('NPROC', '8'))) as p:
        for i, r in enumerate(p.imap(work, tasks, chunksize=1)):
            S, n, c, lines = r
            tot += n; chk += c
            for ln in lines:
                f.write(ln + '\n')
            if i % 10 == 0:
                print('progress', i, '/', len(tasks), 'combos', tot, 'chk', chk, flush=True)
    print('DONE', M.SPEC, 'combos', tot, 'checksum', chk, 'out', OUT, flush=True)
