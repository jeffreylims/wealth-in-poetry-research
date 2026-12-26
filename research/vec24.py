import re,hashlib,hmac
bip=open('english.txt').read().split(); IDX={w:i for i,w in enumerate(bip)}; BS=set(bip)
P1=[2,6,9,18,22,25,45,70,86,100,113,116]
P2=[3,18,28,39,40,56,67,77,80,90,104,114]
def toks(fn):
    t=open(fn).read().lower()
    return [re.sub(r'^[^a-z]+|[^a-z]+$','',w) for w in t.split() if re.sub(r'^[^a-z]+|[^a-z]+$','',w)]

def ck24(idx):
    bits=0
    for i in idx: bits=(bits<<11)|i
    cs=bits & 0xFF; ent=bits>>8
    return cs == hashlib.sha256(ent.to_bytes(32,'big')).digest()[0]

seqs={
 'inter': [x for pair in zip(P1,P2) for x in pair],
 'concat': P1+P2,
 'concatR': P2+P1,
 'sorted': sorted(P1+P2),
}

import coincurve
B58='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
_N=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
H=lambda x:0x80000000+x
def h160(b):
    h=hashlib.new('ripemd160'); h.update(hashlib.sha256(b).digest()); return h.digest()
def b58c(p):
    ch=hashlib.sha256(hashlib.sha256(p).digest()).digest()[:4]
    n=int.from_bytes(p+ch,'big'); o=[]
    while n: n,r=divmod(n,58); o.append(B58[r])
    for b in p:
        if b==0: o.append('1')
        else: break
    return ''.join(reversed(o))
def ckd(k,c,i):
    if i>=0x80000000: data=b'\x00'+k.to_bytes(32,'big')+i.to_bytes(4,'big')
    else: data=coincurve.PrivateKey(k.to_bytes(32,'big')).public_key.format(compressed=True)+i.to_bytes(4,'big')
    I=hmac.new(c,data,hashlib.sha512).digest()
    return (int.from_bytes(I[:32],'big')+k)%_N, I[32:]
def addr44(mn):
    seed=hashlib.pbkdf2_hmac('sha512',mn.encode(),b'mnemonic',2048)
    I=hmac.new(b'Bitcoin seed',seed,hashlib.sha512).digest()
    k,c=int.from_bytes(I[:32],'big'),I[32:]
    for i in (H(44),H(0),H(0),0,0): k,c=ckd(k,c,i)
    return b58c(b'\x00'+h160(coincurve.PrivateKey(k.to_bytes(32,'big')).public_key.format(compressed=True)))

TARGET='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
for fn in ['fulltext.txt','article.txt','words.txt','text_hp.txt','body.txt','rss_clean.txt']:
    T=toks(fn); N=len(T)
    for name,V in seqs.items():
        M=max(V)
        for s in range(0,N-M):
            pos=[s+p-1 for p in V]
            w=[T[p] for p in pos]
            if all(x in BS for x in w):
                idx=[IDX[x] for x in w]
                if ck24(idx):
                    mn=' '.join(w)
                    a=addr44(mn)
                    print('24HIT',fn,name,s,mn,a,flush=True)
                    if a==TARGET: print('*** TARGET ***')
print('done 24')
