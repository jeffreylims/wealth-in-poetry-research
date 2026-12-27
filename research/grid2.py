import sys, time, numpy as np
from fastscan import scan_batch, low, L
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes
import hashlib
IDX = {w: i for i, w in enumerate(Mnemonic('english').wordlist)}
T = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'

def digs(vals, w):
    vals = np.asarray(vals, dtype=np.int64)
    out = np.zeros((vals.size, w), dtype=np.uint8)
    for k in range(w - 1, -1, -1):
        out[:, k] = (vals // (10 ** (w - 1 - k))) % 10
    return out

def verify(K):
    out = []
    d = [int(c) for c in K]
    for s in range(L):
        ws = [low[s+10*i+d[i]] for i in range(12)]
        if not all(w in IDX for w in ws): continue
        v = 0
        for w in ws: v = (v << 11) | IDX[w]
        if (hashlib.sha256((v >> 4).to_bytes(16, 'big')).digest()[0] >> 4) != (v & 0xF): continue
        ph = ' '.join(ws); hit = False
        try:
            sd = Bip39SeedGenerator(ph).Generate('')
            b = Bip44.FromSeed(sd, Bip44Coins.BITCOIN)
            for ch in (0, 1):
                r = b.Purpose().Coin().Account(0).Change(ch)
                for i in range(20):
                    if r.AddressIndex(i).PublicKey().ToAddress() == T: hit = True
        except Exception: pass
        out.append((K, s, ph, hit)); print('   CAND', K, s, ph, 'HIT!!!' if hit else '', flush=True)
    return out

def run(opt, lo, hi, log=False):
    t0 = time.time(); nk = 0; hits = 0; cands = 0
    if opt == 'A':
        lons = np.arange(117000, 121500); DL = digs(lons, 6); wl = 6
    else:
        lons = np.arange(1170000, 1215000); DL = digs(lons, 7); wl = 7
    N = lons.size
    D = np.zeros((N, 12), dtype=np.uint8)
    D[:, 12-wl:] = DL
    for lat in range(lo, hi):
        D[:, :12-wl] = digs([lat], 12-wl)[0]
        idx = scan_batch(D); nk += N
        if len(idx):
            cands += len(idx)
            for j in idx:
                verify(''.join(map(str, D[j])))
        if log and (lat - lo) % 1000 == 0:
            print(f'[{opt}] {lat} k={nk} t={time.time()-t0:.0f}s cands={cands}', flush=True)
    print(f'DONE {opt} {lo}-{hi} keys={nk} t={time.time()-t0:.0f}s cands={cands}', flush=True)
    return cands

if __name__ == '__main__':
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), True)
