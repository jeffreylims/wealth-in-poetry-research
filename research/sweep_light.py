"""全步长槽位扫（跳过组合量过大的 S，例如 S=1）。"""
import os, sys, itertools, hashlib
from multiprocessing import Pool
import sweep_all_S2 as M

def build_tasks():
    tasks = []
    T = M.T; N = M.N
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
            if ok and prod <= 5000000:
                tasks.append((S, off))
    return tasks

if __name__ == '__main__':
    tasks = build_tasks()
    print(M.SPEC, M.N, 'tasks', len(tasks), flush=True)
    tot = chk = 0; hits = 0
    with Pool(int(os.environ.get('NPROC', '8'))) as p:
        for i, r in enumerate(p.imap_unordered(M.work, tasks, chunksize=1)):
            tot += r[0]; chk += r[1]
            if len(r) > 2 and r[2]: hits += len(r[2])
            if i % 10 == 0:
                print('progress', i, '/', len(tasks), 'combos', tot, 'chk', chk, 'hits', hits, flush=True)
    print('DONE', M.SPEC, 'combos', tot, 'checksum', chk, 'hits', hits, flush=True)
