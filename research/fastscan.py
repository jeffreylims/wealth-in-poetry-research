import re, numpy as np
from mnemonic import Mnemonic
WL = set(Mnemonic('english').wordlist)
AP = chr(0x2019); rx = "[A-Za-z]+(?:['" + AP + "][A-Za-z]+)*"
pre = [w.lower() for w in re.findall(rx, "Securing Wealth in Poetry What if you could embed your net worth in a story Photo by Barth Bailey Revolution")]
low = pre + [w.lower() for w in re.findall(rx, open('body.txt').read())]
n = len(low); L = n - 119
isw = np.array([w in WL for w in low])
NB = (L + 63) // 64 + 1          # uint64 words per mask (padded)
WORD = 64 * NB * 8 // 8
P = np.zeros((12, 10, NB), dtype=np.uint64)
for i in range(12):
    for d in range(10):
        arr = isw[10*i + d: 10*i + d + L]
        pad = np.zeros(NB * 64, dtype=bool); pad[:L] = arr
        P[i, d] = np.packbits(pad, bitorder='little').view(np.uint64)[:NB]

def scan_batch(D):   # D: (B,12) uint8 digits
    m = P[0][D[:, 0]].copy()
    for i in range(1, 12):
        m &= P[i][D[:, i]]
    return np.flatnonzero(m.any(axis=1))

if __name__ == '__main__':
    import time
    rng = np.random.default_rng(0)
    B = 20000
    D = rng.integers(0, 10, size=(B, 12), dtype=np.uint8)
    t0 = time.time(); c = 0
    for _ in range(20):
        c += len(scan_batch(D))
    dt = time.time() - t0
    print('%.0f keys/s, 假候选 %d' % (B*20/dt, c))
    D2 = np.array([[3,8,8,9,0,6,7,7,0,0,4,4]], dtype=np.uint8)
    print('示例2自检:', scan_batch(D2))
