import re, itertools, os
from multiprocessing import Pool
import coincurve
import btcderive as B
from scan_step import bip_list, bip_index, bip, checksum_ok, fast_derive, TARGET
import n2scan as N2

DONE='n2done'; os.makedirs(DONE, exist_ok=True)

def work(item):
    i,args = item
    fn,n2,nm,sh,bases,sets=args
    T=N2.TD[fn]; n=chk=0; hit=None
    for combo in itertools.product(*sets):
        n+=1
        idx=[bip_index[T[bases[k]+d]] for k,d in enumerate(combo)]
        if not checksum_ok(idx): continue
        chk+=1
        if N2.addr_of(idx)==TARGET:
            hit=(fn,n2,nm,sh,' '.join(bip_list[i2] for i2 in idx)); print('HIT',hit,flush=True)
    open(f'{DONE}/{i}','w').write('x')
    return i,n,chk,hit

if __name__=='__main__':
    tasks=list(enumerate(N2.gen()))
    todo=[(i,a) for i,a in tasks if not os.path.exists(f'{DONE}/{i}')]
    print('total',len(tasks),'todo',len(todo),flush=True)
    with Pool(8) as p:
        for i,n,chk,hit in p.imap_unordered(work,todo,chunksize=1):
            print('done',i,n,chk,bool(hit),flush=True)
    print('ALL DONE')
