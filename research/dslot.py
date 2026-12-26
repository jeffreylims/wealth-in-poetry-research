"""通用：给定12位数字串候选，按“位置 = S*k + 数字”的槽位规则，
对全文所有 (file,S,off) 切法做 BIP39 校验 + BIP44 compressed 地址比对。"""
import re, itertools, sys, hashlib
import coincurve
import scan_step as SS

FILES = ('words.txt', 'fulltext.txt', 'article.txt', 'text_hp.txt')
_cache = {}


def slots_for(fn, S, off):
    key = (fn, S, off)
    if key in _cache:
        return _cache[key]
    toks = toks_of(fn)
    N = len(toks)
    out = []
    ok = True
    for k in range(12):
        b = S * k + off
        c = [d for d in range(10) if b + d < N and toks[b + d] in SS.bip]
        if not c:
            ok = False
            break
        out.append(c)
    res = out if ok else None
    _cache[key] = res
    return res


_tcache = {}


def toks_of(fn):
    if fn not in _tcache:
        _tcache[fn] = [re.sub(r'^[^a-z]+|[^a-z]+$', '', x.lower())
                       for x in open(fn).read().split()]
        _tcache[fn] = [t for t in _tcache[fn] if t]
    return _tcache[fn]


def idx12_for(fn, S, off, digits):
    """digits: list of 12 ints -> token positions or None"""
    sl = slots_for(fn, S, off)
    if sl is None:
        return None
    pos = []
    for k, d in enumerate(digits):
        if d not in sl[k]:
            return None
        pos.append(S * k + off + d)
    return pos


def check_idx(idx12):
    if not SS.checksum_ok(idx12):
        return False
    return SS.addrs_for(idx12)[0] == SS.TARGET


def check_digits(fn, S, off, digits):
    pos = idx12_for(fn, S, off, digits)
    if pos is None:
        return None
    toks = toks_of(fn)
    idx12 = [SS.bip_index[toks[p]] for p in pos]
    if check_idx(idx12):
        return ' '.join(SS.bip_list[i] for i in idx12)
    return None


def all_slots(fn):
    toks = toks_of(fn)
    N = len(toks)
    out = []
    for S in range(1, (N - 10) // 11 + 1):
        for off in (0, 1):
            sl = slots_for(fn, S, off)
            if sl:
                out.append((S, off, sl))
    return out
