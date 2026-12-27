import re, json, hashlib, time, numpy as np
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes

WL = Mnemonic('english').wordlist; IDX = {w: i for i, w in enumerate(WL)}
T = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
AP = chr(0x2019)
rx = "[A-Za-z]+(?:['" + AP + "][A-Za-z]+)*"
prefix = "Securing Wealth in Poetry What if you could embed your net worth in a story Photo by Barth Bailey Revolution"
pre = [w.lower() for w in re.findall(rx, prefix)]
body = [w.lower() for w in re.findall(rx, open('body.txt').read())]
low = pre + body + ["we","are","all","connected","by","a","few","degrees","from","someone","who","has","experienced","or","is","experiencing","a","similar","story"]
n = len(low); L = n - 119
isw = np.array([w in IDX for w in low])
M = np.zeros((12, 10, L), bool)
for i in range(12):
    for d in range(10):
        M[i, d] = isw[10*i + d: 10*i + d + L]

def check_key(K):
    d = [int(c) for c in K]
    mask = M[0, d[0]].copy()
    for i in range(1, 12):
        mask &= M[i, d[i]]
        if not mask.any(): return []
    out = []
    for s in np.flatnonzero(mask):
        ws = [low[s + 10*i + d[i]] for i in range(12)]
        v = 0
        for w in ws: v = (v << 11) | IDX[w]
        if (hashlib.sha256((v >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (v & 0xF):
            out.append((int(s), ' '.join(ws)))
    return out

def derive(ph):
    sd = Bip39SeedGenerator(ph).Generate('')
    hits = []
    try:
        b = Bip44.FromSeed(sd, Bip44Coins.BITCOIN)
        for ch in (0, 1):
            r = b.Purpose().Coin().Account(0).Change(ch)
            for i in range(20):
                if r.AddressIndex(i).PublicKey().ToAddress() == T: hits.append('BIP44/%d/%d' % (ch, i))
    except Exception: pass
    return hits

def keys_from(lat, lon):
    ks = set()
    li = len(str(int(abs(lat)))); oi = len(str(int(abs(lon))))
    for ld in range(1, 7):
        for od in range(1, 7):
            if li + ld + oi + od != 12: continue
            a = ('%.*f' % (ld, abs(lat))).replace('.', '')
            b = ('%.*f' % (od, abs(lon))).replace('.', '')
            if len(a) + len(b) == 12:
                ks.add(a + b); ks.add(b + a)
    return ks

src = {}
for f in ('places.json', 'geoplaces.json'):
    for k, v in json.load(open(f)).items():
        if v: src.setdefault(k, (v[0], v[1]))
for b in ['澳门','蓬莱','嘉义市','淡水区','金门县','烟台山']: src.pop(b, None)
src.update({'澳门':(22.1987,113.5439),'蓬莱':(37.811,120.757),'嘉义':(23.4801,120.4491),
            '淡水':(25.170,121.440),'金门':(24.4367,118.3186),'马祖':(26.157,119.95),
            '台北101':(25.0339,121.5645),'最高法院':(38.8906,77.0044)})
keymap = {}
for name, (lat, lon) in src.items():
    for s in (0.0, 1e-4, 1e-3):
        rng = [0] if s == 0 else [-3,-2,-1,0,1,2,3]
        for a in rng:
            for b in rng:
                for K in keys_from(lat + a*s, lon + b*s):
                    keymap.setdefault(K, name)
print('钥匙', len(keymap), '词数', n, flush=True)
t0 = time.time(); hits = 0
for K, name in keymap.items():
    for s, ph in check_key(K):
        hits += 1
        print(' 候选: %s | %s | s=%d | %s | %s' % (K, name, s, ph, derive(ph)), flush=True)
print('完成 %d 候选 耗时 %.1fs' % (hits, time.time()-t0))
