import re,hashlib
bip=open('english.txt').read().split(); IDX={w:i for i,w in enumerate(bip)}; BS=set(bip)
TARGET='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'

def checksum_ok(idx):
    bits=0
    for i in idx: bits=(bits<<11)|i
    return (bits&0xF)==(hashlib.sha256((bits>>4).to_bytes(16,'big')).digest()[0]>>4)

import sys
sys.path.insert(0,'.')
from derive_check import *
# use derive_check addr func if present
import derive_check as DC
FUNCS = [n for n in dir(DC) if 'addr' in n.lower()]
print('derive funcs', FUNCS)

def toks(fn):
    t=open(fn).read().lower()
    return [re.sub(r'^[^a-z]+|[^a-z]+$','',w) for w in t.split() if re.sub(r'^[^a-z]+|[^a-z]+$','',w)]

FILES=['fulltext.txt','article.txt','words.txt','text_hp.txt','body.txt','rss_clean.txt']
TOK={fn:toks(fn) for fn in FILES}

def check_vec(vec, tag):
    for fn in FILES:
        T=TOK[fn]; N=len(T)
        for s in (-1,0,1):
            pos=[p-1+s for p in vec]
            if min(pos)<0 or max(pos)>=N: continue
            w=[T[p] for p in pos]
            if all(x in BS for x in w):
                idx=[IDX[x] for x in w]
                if checksum_ok(idx):
                    print('CHECKSUM-HIT',tag,fn,s,w)
                    # derive
                    phrase=' '.join(w)
                    try:
                        if hasattr(DC,'addr_for_phrase'):
                            a=DC.addr_for_phrase(phrase)
                            print(' addr',a)
                    except Exception as e: print(' err',e)
                    print('PHRASE', phrase)
