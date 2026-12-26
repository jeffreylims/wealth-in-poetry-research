# -*- coding: utf-8 -*-
"""第7轮：把字数基准 N 当自由参数整段扫（2350..2800），不再只试少数几个点。
对每个 (分词, N, floor/round/ceil, shift) 生成 12 槽位候选，BIP39 剪枝后枚举全部数字向量。"""
import re, os, sys, math, hashlib, hmac, itertools, time
from multiprocessing import Pool
import coincurve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_step import bip_list, bip_index, bip, checksum_ok, fast_derive, TARGET
import btcderive as B

FILES = ['article.txt', 'words.txt']
def toks(fn):
    t = open(fn).read()
    return [x for x in (re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()) if x]

TD = {fn: toks(fn) for fn in FILES}

def addr_of(idx):
    mn = ' '.join(bip_list[i] for i in idx)
    seed = B.mnemonic_to_seed(mn, '')
    k = fast_derive(seed)
    return B.addr_p2pkh(coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True))

def gen():
    tasks = []
    for fn in FILES:
        T = TD[fn]; N = len(T)
        for n2 in range(2350, 2801):
            for nm, f in (('round', lambda k, n2=n2: round(k*n2/12)),
                          ('floor', lambda k, n2=n2: (k*n2)//12),
                          ('ceil', lambda k, n2=n2: -(-(k*n2)//12))):
                for sh in (-2, -1, 0, 1, 2):
                    bases = [f(k) + sh for k in range(12)]
                    if min(bases) < 0 or max(bases) + 9 >= N: continue
                    sets = [[d for d in range(10) if T[bases[k]+d] in bip] for k in range(12)]
                    prod = 1
                    for s in sets: prod *= len(s)
                    if prod == 0 or prod > 2000000: continue
                    tasks.append((fn, n2, nm, sh, bases, sets, prod))
    return tasks

DONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nfdone')
os.makedirs(DONE, exist_ok=True)

def work(item):
    i, args = item
    fn, n2, nm, sh, bases, sets, prod = args
    T = TD[fn]
    chk = 0; hit = None
    for combo in itertools.product(*sets):
        idx = [bip_index[T[bases[k]+d]] for k, d in enumerate(combo)]
        if not checksum_ok(idx): continue
        chk += 1
        if addr_of(idx) == TARGET:
            hit = ' '.join(bip_list[i2] for i2 in idx)
            print('HIT', fn, n2, nm, sh, hit, flush=True)
    open(os.path.join(DONE, str(i)), 'w').write('x')
    return i, chk, hit

if __name__ == '__main__':
    tasks = gen()
    print('tasks', len(tasks), 'combos', sum(t[6] for t in tasks), flush=True)
    todo = [(i, t) for i, t in enumerate(tasks) if not os.path.exists(os.path.join(DONE, str(i)))]
    print('todo', len(todo), flush=True)
    t0 = time.time(); tot = (0); hits = 0; n = 0
    with Pool(8) as p:
        for i, c, hit in p.imap_unordered(work, todo, chunksize=4):
            tot += c; n += 1
            if hit: hits += 1
            if n % 100 == 0:
                print('progress', n, '/', len(todo), 'chk', tot, 'hits', hits, 't', round(time.time()-t0), flush=True)
    print('DONE run', n, 'chk', tot, 'hits', hits, 't', round(time.time()-t0), flush=True)
