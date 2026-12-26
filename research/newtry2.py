# -*- coding: utf-8 -*-
"""第7轮新试验：24 词路径 + 示例元组派生数字向量。"""
import re, hashlib, hmac, itertools, sys
import coincurve
import btcderive as B
from scan_step import bip_list, bip_index, bip, fast_derive, TARGET

FILES = ['fulltext.txt', 'article.txt', 'text_hp.txt', 'body.txt', 'words.txt', 'rss_clean.txt']

def toks(fn):
    t = open(fn).read()
    return [x for x in (re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()) if x]

TD = {fn: toks(fn) for fn in FILES}

def addr_of(mn):
    seed = B.mnemonic_to_seed(mn, '')
    k = fast_derive(seed)
    return B.addr_p2pkh(coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True))

def chk12(idx):
    x = 0
    for i in idx: x = (x << 11) | i
    return (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (x & 0xF)

def chk24(idx):
    x = 0
    for i in idx: x = (x << 11) | i
    ent = (x >> 8).to_bytes(32, 'big')
    return hashlib.sha256(ent).digest()[0] == (x & 0xFF)

def test_pos(fn, pos, label, nwords=12):
    T = TD[fn]; N = len(T)
    if len(pos) != nwords or min(pos) < 0 or max(pos) >= N: return None
    ws = [T[p] for p in pos]
    if any(w not in bip for w in ws): return None
    idx = [bip_index[w] for w in ws]
    ok = chk12(idx) if nwords == 12 else chk24(idx)
    if not ok: return None
    a = addr_of(' '.join(ws))
    return (label, fn, pos, ' '.join(ws), a, a == TARGET)

# ---------- 1) 24 词路径：24 位数字源，N/24 缩放 ----------
d24_src = {
    'ex1phones24': '269182225457086100113116',
    'ex1phones24_rev': '269182225457086100113116'[::-1],
    'ex1phone_interleave': ''.join(a+b for a,b in zip('269182225457','086100113116')),
}
# 24 位 slot 的缩放：p_k = round(k*N/24) + d_k
hits = []
checked = 0
for label, ds in d24_src.items():
    d = [int(c) for c in ds]
    for fn in FILES:
        T = TD[fn]; N = len(T)
        for fname, f in [('round', lambda k, N=N: round(k*N/24)),
                         ('floor', lambda k, N=N: (k*N)//24),
                         ('ceil', lambda k, N=N: -(-(k*N)//24))]:
            for sh in (-2,-1,0,1,2):
                for base in (0,1):
                    pos = [f(k+base)+d[k]+sh if base==0 else f(k)+d[k]+sh for k in range(24)]
                    r = test_pos(fn, pos, f'{label}:{fname}:sh{sh}:b{base}', 24)
                    checked += 1
                    if r: hits.append(r); print('24-CAND', r, flush=True)
print('24word checked', checked, 'cands', len(hits))

# ---------- 2) 示例元组派生的 12 位数字向量 ----------
T1 = [2,6,9,18,22,25,45,70,86,100,113,116]
T2 = [3,18,28,39,40,56,67,77,80,90,104,114]
def mod10(xs): return ''.join(str(v % 10) for v in xs)
def gaps(xs): return [xs[0]] + [xs[i]-xs[i-1] for i in range(1, len(xs))]
srcs = {
    't1_mod10': mod10(T1), 't1_mod10_rev': mod10(T1)[::-1],
    't2_mod10': mod10(T2),
    't1_gaps': mod10(gaps(T1)), 't2_gaps': mod10(gaps(T2)),
    't1_t2_sum': mod10([a+b for a,b in zip(T1,T2)]),
    't1_t2_absdiff': mod10([abs(a-b) for a,b in zip(T1,T2)]),
    't1_t2_lastdigit_interleave': ''.join(str(T1[i]%10)+str(T2[i]%10) for i in range(12))[:12],
}
# 例1 两个电话数字交错（12 位取法）
p1 = '269182225457'; p2 = '086100113116'
srcs['phones_interleave'] = ''.join(a+b for a,b in zip(p1,p2))[:12]
srcs['phones_sum_col'] = ''.join(str((int(a)+int(b)) % 10) for a,b in zip(p1,p2))
srcs['phones_diff_col'] = ''.join(str(abs(int(a)-int(b))) for a,b in zip(p1,p2))

def greedy(s, maxL=4):
    out=[]; prev=0; i=0
    while i < len(s) and len(out) < 12:
        best=None
        for L in range(1, min(maxL, len(s)-i)+1):
            v=int(s[i:i+L])
            if v>prev: best=(v,L); break
        if best is None: return None
        out.append(best[0]); prev=best[0]; i+=best[1]
    return out if len(out)==12 else None

cands = []
checked2 = 0
for label, ds in srcs.items():
    d = [int(c) for c in ds]
    for fn in FILES:
        T = TD[fn]; N = len(T)
        for nm, f in [('round', lambda k, N=N: round(k*N/12)),
                      ('floor', lambda k, N=N: (k*N)//12),
                      ('ceil', lambda k, N=N: -(-(k*N)//12))]:
            for sh in (-2,-1,0,1,2):
                pos = [f(k)+d[k]+sh for k in range(12)]
                checked2 += 1
                r = test_pos(fn, pos, f'{label}:{nm}:sh{sh}')
                if r: cands.append(r); print('12CAND', r, flush=True)
        # step10 all offsets
        for off in range(0, N-10):
            pos=[off+10*k+d[k] for k in range(12)]
            checked2 += 1
            r = test_pos(fn, pos, f'{label}:step10:{off}')
            if r: cands.append(r); print('12CAND', r, flush=True)
    g = greedy(ds)
    if g:
        for fn in FILES:
            for base in (0,1):
                r = test_pos(fn, [x-base for x in g], label+':greedy')
                checked2 += 1
                if r: cands.append(r); print('12CAND', r, flush=True)
print('12vec checked', checked2, 'cands', len(cands))
