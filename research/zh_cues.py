# -*- coding: utf-8 -*-
"""第九轮：把"中文/文化锚点"那套建议做成可验证的封闭测试。

覆盖三族、全部可枚举形式：
 A. 拼音/中文词在文中的**位置**当 12 个词位（首现位置、全部出现、逆序、取模、差分、A1Z26 偏移）
 B. 章节标题**字母数 / 词数 / 位置**当 12 位数字（GPS 槽位框架、等步长、N/12 取整三种公式）
 C. 中文数字笔画/谐音等能落成具体数字串的（金8 元4 宝8、元宝2 词、五=5 等）拼串测试

任何一个候选只要能凑出全 BIP39 且校验和通过的短语，就跑 BIP44 0/0 比目标地址。
"""
import re, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
from gps_sweep import ts, tr, bip44_addr, cksum_ok, BIPIDX, BIP, TARGET, FILES

TOK = {}
for fn in FILES:
    raw = open(fn).read()
    TOK[fn + ':split'] = ts(raw)
    TOK[fn + ':regex'] = tr(raw)

tested = 0
scans = 0
vect = 0
phrases = {}
hits = []


def try_phrase(idx, tag):
    global tested
    tested += 1
    if not cksum_ok(idx):
        return
    ph = ' '.join(BIP[i] for i in idx)
    if ph in phrases:
        return
    phrases[ph] = tag
    a = bip44_addr(ph)
    if a == TARGET:
        hits.append((tag, ph))
        print('HIT', tag, ph, flush=True)


def test_vec(vec, tag):
    """vec 当 12 个绝对词位"""
    global vect
    vect += 1
    for name, T in TOK.items():
        n = len(T)
        for v, vt in ((vec, ''), (list(reversed(vec)), 'rev'),
                      ([x % n for x in vec], 'mod'),
                      ([min(x, n - 1 - (max(vec) - x)) for x in vec], '')):
            if vt == 'mod' and max(v) >= n:
                pass
            if any(x < 0 or x >= n for x in v):
                continue
            ws = [T[x] for x in v]
            if not all(w in BIPIDX for w in ws):
                continue
            try_phrase([BIPIDX[w] for w in ws], '%s|%s|%s' % (tag, name, vt or 'id'))


def gps_frame(digits, tag):
    """12 位数字 → 位置 = 10i+d，扫全部窗口"""
    global scans
    if len(digits) != 12:
        return
    for name, T in TOK.items():
        scans += len(T) - 119
        n = len(T)
        for s in range(0, n - 119):
            ws = [T[s + 10 * i + digits[i]] for i in range(12)]
            if not all(w in BIPIDX for w in ws):
                continue
            try_phrase([BIPIDX[w] for w in ws], '%s|%s|s=%d' % (tag, name, s))


def linear(digits, tag):
    """N/12 取整 + d_k（本例公式）与 等步长 10 + d_k"""
    global scans
    if len(digits) != 12:
        return
    for name, T in TOK.items():
        scans += len(T) - 119
        n = len(T)
        for nm, f in (('round', lambda k: round(k * n / 12)),
                      ('floor', lambda k: k * n // 12),
                      ('step10', lambda k: 10 * k)):
            for sh in (-1, 0, 1):
                p = [f(k) + digits[k] + sh for k in range(12)]
                if min(p) < 0 or max(p) >= n:
                    continue
                ws = [T[x] for x in p]
                if not all(w in BIPIDX for w in ws):
                    continue
                try_phrase([BIPIDX[w] for w in ws], '%s|%s|%s|sh%d' % (tag, name, nm, sh))


# ---------- A. 拼音词位置 ----------
KW = {'yeye': [28, 90, 181, 279, 519], 'yuanbao': [462, 498, 524],
      'tael': [238], 'taels': [272, 423], 'qingdao': [446, 513],
      'kuomintang': [307], 'qin': [504], 'cpc': [324, 364], 'kmt': [308],
      'taiwan': [266, 557], 'canada': [564], 'china': [47, 61, 323, 584],
      'chinese': [159]}
allpos = sorted(p for v in KW.values() for p in v)
print('拼音词位（去重排序）', allpos, flush=True)
for tag, v in (('py_first12', allpos[:12]), ('py_last12', allpos[-12:]),
               ('py_first_each', [v[0] for v in KW.values()][:12])):
    if len(v) == 12:
        test_vec(v, tag)
# A1Z26 首字母 + 位置组合
A1 = {'yeye': 25, 'yuanbao': 25, 'tael': 20, 'qingdao': 17, 'kuomintang': 11,
      'qin': 17, 'cpc': 3, 'kmt': 11, 'taiwan': 20, 'canada': 3, 'china': 3, 'chinese': 3}
seq = [A1[k] for k in ('yeye', 'yuanbao', 'tael', 'qingdao', 'kuomintang', 'qin', 'cpc', 'taiwan', 'canada', 'china', 'kmt', 'chinese')]
d = [x % 10 for x in seq]
gps_frame(d, 'py_a1z26')
linear(d, 'py_a1z26')

# ---------- B. 章节标题 ----------
HEADS = ['revolution', 'fiat', 'bitcoin', 'touchpoints', 'steganography', 'trithemianseeds']
lens = [10, 4, 7, 11, 13, 15]
pos0 = [336, 617, 780, 904, 1270, 1555]
cands = {
    'head_lens': ''.join(map(str, lens)),                 # 1047111315  (10)
    'head_lens_pad': ('0' + ''.join(map(str, lens))),      # 01047111315 (11)
    'head_lens_pad2': ('00' + ''.join(map(str, lens))),    # 001047111315 (12)
    'head_pos': ''.join('%02d' % (p % 100) for p in pos0),  # 6×2 位
    'head_pos_d3': ''.join(str(p % 1000) for p in pos0)[:12],
}
for tag, s in cands.items():
    if len(s) == 12:
        dd = [int(c) for c in s]
        gps_frame(dd, 'head:' + tag)
        linear(dd, 'head:' + tag)
    elif len(s) > 12:
        for i in range(0, len(s) - 11):
            dd = [int(c) for c in s[i:i + 12]]
            gps_frame(dd, 'head:%s@%d' % (tag, i))
            linear(dd, 'head:%s@%d' % (tag, i))
    else:
        for pad in range(12 - len(s), 13 - len(s)):
            dd = [int(c) for c in ('0' * pad + s)]
            gps_frame(dd, 'head:%s+%dpad' % (tag, pad))
            linear(dd, 'head:%s+%dpad' % (tag, pad))
# 标题位置当词位（6 个不够 12）→ 与字母数交错
mix = []
for p, l in zip(pos0, lens):
    mix += [p, l]
test_vec(mix, 'head_pos_len_mix')

# ---------- C. 中文数字/笔画拼串 ----------
strokes = {'jieye': 18, 'yuanbao': 12, 'tael': 7, 'qingdao': 18, 'qin': 10}
sc = ''.join(str(v) for v in strokes.values())
for tag, s in (('stroke', sc), ('stroke_rev', sc[::-1])):
    for pad in range(0, 13 - len(s)):
        dd = [int(c) for c in ('0' * pad + s)]
        gps_frame(dd, '%s+%dpad' % (tag, pad))
        linear(dd, '%s+%dpad' % (tag, pad))
# 故事里的中文数字串（智谱给的那串）
for tag, s in (('zh_num', '510404050618'), ('zh_num2', '5104040506182'),
               ('zh_num3', '51040405061822')):
    if len(s) == 12:
        dd = [int(c) for c in s]
        gps_frame(dd, tag)
        linear(dd, tag)

print('词位向量', vect, '窗口扫描次数', scans, '全BIP39且过校验和', tested, '唯一合法短语', len(phrases), '命中', len(hits), flush=True)
