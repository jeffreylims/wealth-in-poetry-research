"""对给定的数字串（12 位），在 4 种分词 × S=1..511 × off∈{0,1} 的全部切法上套槽位筛选，
通过者过 BIP39 校验和 + BIP44 地址比对。"""
import re, sys, hashlib, hmac
import coincurve

BIP_LIST = open('english.txt').read().split()
BIP_INDEX = {w: i for i, w in enumerate(BIP_LIST)}
BIP = set(BIP_LIST)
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


def toks(fn):
    t = open(fn).read()
    return [re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower()) for w in t.split()
            if re.sub(r'^[^a-z]+|[^a-z]+$', '', w.lower())]

FILES = ['fulltext.txt', 'body.txt', 'article.txt', 'text_hp.txt', 'words.txt']
T = {fn: toks(fn) for fn in FILES}


def test_digits(ds):
    """ds: 12-char digit string. returns list of hits."""
    digits = [int(c) for c in ds]
    out = []
    for fn in FILES:
        t = T[fn]; N = len(t)
        for S in range(1, 512):
            if 11 * S >= N: break
            for off in (0, 1):
                pos = [S * k + off + digits[k] for k in range(12)]
                if pos[-1] >= N: continue
                w = [t[p] for p in pos]
                if all(x in BIP for x in w):
                    idx = [BIP_INDEX[x] for x in w]
                    x = 0
                    for i in idx: x = (x << 11) | i
                    ent = x >> 4; want = x & 0xF
                    ok = (hashlib.sha256(ent.to_bytes(16, 'big')).digest()[0] >> 4) == want
                    rec = (fn, S, off, ' '.join(w), ok)
                    if ok:
                        seed = hashlib.pbkdf2_hmac('sha512', rec[3].encode(), b'mnemonic', 2048)
                        if addr_bip44(seed) == TARGET:
                            out.append(('HIT', rec))
                        else:
                            out.append(('BIP39OK', rec))
                    else:
                        out.append(('slot', rec))
    return out


if __name__ == '__main__':
    cands = sys.argv[1:]
    for c in cands:
        r = test_digits(c)
        for kind, rec in r:
            print(kind, c, rec)
