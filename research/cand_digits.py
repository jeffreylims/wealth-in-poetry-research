"""给定 12 位数字串候选，套多种公式（N/12 缩放、等步长、贪心递增），多分词多移位，查 BIP39 校验和 + BIP44 地址。"""
import re, hashlib, hmac, itertools
import coincurve

bip_list = open('english.txt').read().split()
bip_index = {w: i for i, w in enumerate(bip_list)}
bip = set(bip_list)
TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
H = lambda x: 0x80000000 + x

def hash160(b):
    h = hashlib.new('ripemd160'); h.update(hashlib.sha256(b).digest()); return h.digest()

def b58check(payload):
    h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(payload + h, 'big'); out = []
    while n:
        n, r = divmod(n, 58); out.append(B58[r])
    for b in payload:
        if b == 0: out.append('1')
        else: break
    return ''.join(reversed(out))

def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + i.to_bytes(4, 'big')
    else:
        data = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True) + i.to_bytes(4, 'big')
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]

def addr_bip44(seed):
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    for i in (H(44), H(0), H(0), 0, 0):
        k, c = ckd(k, c, i)
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    return b58check(b'\x00' + hash160(pub))

def checksum_ok(idx12):
    x = 0
    for i in idx12: x = (x << 11) | i
    return (hashlib.sha256((x >> 4).to_bytes(16, 'big')).digest()[0] >> 4) == (x & 0xF)

_cache={}
def toks(fn):
    if fn not in _cache:
        t=open(fn).read()
        _cache[fn]=[re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower()) for w in t.split() if re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower())]
    return _cache[fn]

FILES=('fulltext.txt','article.txt','body.txt','words.txt','text_hp.txt','rss_clean.txt')
tested=0; hits=[]
def try_pos(fn, pos):
    global tested
    T=toks(fn); N=len(T)
    if any(p<0 or p>=N for p in pos): return
    ws=[T[p] for p in pos]
    if any(w not in bip for w in ws): return
    idx=[bip_index[w] for w in ws]
    tested+=1
    if not checksum_ok(idx): return
    mn=' '.join(ws)
    seed=hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
    if addr_bip44(seed)==TARGET:
        hits.append((fn,pos,mn)); print('HIT', fn, pos, mn, flush=True)

def test_digits(ds, src=''):
    if len(ds)<12: return
    ds=ds[:12]
    d=[int(c) for c in ds]
    for fn in FILES:
        T=toks(fn); N=len(T)
        for shift in range(-2,3):
            for base in (0,1):
                # N/12 rounding
                pos=[round((k+base)*N/12)+d[k]+shift for k in range(12)]
                try_pos(fn,pos)
                pos=[ (k+base)*N//12 + d[k]+shift for k in range(12)]
                try_pos(fn,pos)
                pos=[ -(-((k+base)*N)//12) + d[k]+shift for k in range(12)]
                try_pos(fn,pos)
            # step 10 + offset
        for S in (10,):
            for off in range(0, min(600, N-10)):
                pos=[off+S*k+d[k] for k in range(12)]
                try_pos(fn,pos)
    # greedy
    for fn in FILES:
        T=toks(fn); N=len(T)
        # from full digit string
        s=ds
        prev=0
        for _ in range(12):
            found=False
            for L in range(1, min(4, len(s))+1):
                if L> len(s)-0: break
                v=int(s[:L])
                if v>prev:
                    prev=v; s=s[L:]; found=True; break
            if not found: break
        if len(s)==0: pass

if __name__=='__main__':
    coords={
      'jesus_oxford': (51.75333,-1.25556),
      'mount_vernon': (38.7079,-77.0861),
      'supreme_court': (38.8906,-77.0044),
      'oxford_city': (51.7520,-1.2577),
      'frankfurt': (50.1109,8.6821),
      'sponheim': (49.7869,7.6436),
      'qingdao': (36.0671,120.3826),
    }
    cands={}
    for name,(la,lo) in coords.items():
        for fmt in [f'{abs(la):.4f}{abs(lo):.4f}', f'{abs(la):.3f}{abs(lo):.4f}', f'{abs(la):.4f}{abs(lo):.3f}']:
            ds=re.sub(r'\D','',fmt)
            if len(ds)>=12: cands[f'{name}:{fmt}']=ds[:12]
            if len(ds)==11: cands[f'{name}:{fmt}:pad0']='0'+ds
    for k,v in cands.items():
        print(k,v)
        test_digits(v,k)
    print('tested',tested,'hits',hits)
