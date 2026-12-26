import re, sys, hashlib, hmac, itertools
bip_list = open('english.txt').read().split() if __import__('os').path.exists('english.txt') else open('english_official.txt').read().split()
BIP = set(bip_list)
IDX = {w:i for i,w in enumerate(bip_list)}
TARGET = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
FILES = ['fulltext.txt','article.txt','words.txt','text_hp.txt','body.txt','rss_clean.txt']

def toks(fn):
    t = open(fn).read().lower()
    return [re.sub(r'^[^a-z]+|[^a-z]+$','',w) for w in t.split() if re.sub(r'^[^a-z]+|[^a-z]+$','',w)]

P1 = [2,6,9,18,22,25,45,70,86,100,113,116]
P2 = [3,18,28,39,40,56,67,77,80,90,104,114]

def bip39_ok(idx):
    if any(i<0 or i>=2048 for i in idx): return False
    bits = 0
    for i in idx: bits = (bits<<11)|i
    cs = bits & 0xF
    ent = bits >> 4
    h = hashlib.sha256(ent.to_bytes(16,'big')).digest()[0] >> 4
    return cs == h

def report(tag, words):
    print('HIT', tag, ' '.join(words)); sys.stdout.flush()

seen_hits = 0
for fn in FILES:
    T = toks(fn); N = len(T)
    for tname, P in (('P1',P1),('P2',P2)):
        M = max(P)
        # plain shift
        for s in range(0, N-M):
            pos = [s+p-1 for p in P]
            w = [T[p] for p in pos]
            if all(x in BIP for x in w):
                if bip39_ok([IDX[x] for x in w]): report(f'{fn} {tname} shift={s}', w)
        # flipped (window L in 110..140, pos = s + L - p)
        for L in range(110, 141):
            if L <= M: continue
            for s in range(0, N-L):
                pos = [s + L - p for p in P]
                if any(p<0 or p>=N for p in pos): continue
                w = [T[p] for p in pos]
                if all(x in BIP for x in w):
                    if bip39_ok([IDX[x] for x in w]): report(f'{fn} {tname} L={L} s={s} flip', w)
        # scaled within L
        for L in range(110, 141):
            sc = [1 + round((p-1)*(L-1)/(M-1)) for p in P]
            if len(set(sc)) < 12: continue
            for s in range(0, N-L+1):
                pos = [s+x-1 for x in sc]
                w = [T[p] for p in pos]
                if all(x in BIP for x in w):
                    if bip39_ok([IDX[x] for x in w]): report(f'{fn} {tname} L={L} s={s} scale', w)
    print('done', fn, flush=True)
print('ALL DONE')
