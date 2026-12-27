import sys, grid2
from multiprocessing import Pool
opt = sys.argv[1]; lo = int(sys.argv[2]); hi = int(sys.argv[3]); mid = (lo + hi)//2
def w(r): return grid2.run(opt, r[0], r[1])
if __name__ == '__main__':
    with Pool(2) as p:
        res = p.map(w, [(lo, mid), (mid, hi)])
    print('POOL DONE', opt, lo, hi, 'cands', sum(res))
