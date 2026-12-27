import re, hashlib
FILES = ['article.txt', 'body.txt', 'fulltext.txt', 'text_hp.txt',
         'words.txt', 'rss_clean.txt', 'body_apos.txt']


def ts(t):
    return [x for x in (re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', w.lower()) for w in t.split()) if x]


def tr(t):
    return [w.lower() for w in re.findall(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*", t)]


BIPIDX = {w: i for i, w in enumerate(open('english.txt').read().split())}
seen = {}
order = []
for fn in FILES:
    raw = open(fn).read()
    for f in (ts, tr):
        T = f(raw)
        for s in range(0, len(T) - 119):
            w = tuple(T[s:s + 120])
            k = hashlib.blake2b(' '.join(w).encode(), digest_size=8).digest()
            if k not in seen:
                seen[k] = (w, fn, s)
                order.append(k)
prods = []
for k in order:
    w = seen[k][0]
    p = 1
    for i in range(12):
        c = sum(1 for d in range(10) if w[10 * i + d] in BIPIDX)
        p *= c
        if p > 10 ** 7:
            break
    prods.append((p, seen[k][1], seen[k][2]))
prods.sort()
print('窗口', len(order))
print('中位乘积', prods[len(prods) // 2][0], '最大三个', prods[-3:])
print('>1e5', sum(1 for p in prods if p[0] > 10 ** 5),
      '>1e6', sum(1 for p in prods if p[0] > 10 ** 6),
      '>1e7', sum(1 for p in prods if p[0] > 10 ** 7))
print('短语总数估计', sum(p[0] for p in prods) // 16)
