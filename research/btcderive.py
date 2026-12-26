import hashlib, hmac, struct

# secp256k1
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8

def point_add(p, q):
    if p is None: return q
    if q is None: return p
    if p[0] == q[0] and p[1] != q[1]: return None
    if p == q:
        lam = (3*p[0]*p[0] * pow(2*p[1], -1, P)) % P
    else:
        lam = ((q[1]-p[1]) * pow(q[0]-p[0], -1, P)) % P
    x = (lam*lam - p[0] - q[0]) % P
    y = (lam*(p[0]-x) - p[1]) % P
    return (x, y)

def point_mul(k, p):
    r = None
    while k:
        if k & 1: r = point_add(r, p)
        p = point_add(p, p)
        k >>= 1
    return r

def ser_pub(p, compressed=True):
    x, y = p
    if compressed:
        return bytes([2 + (y & 1)]) + x.to_bytes(32, 'big')
    return b'\x04' + x.to_bytes(32, 'big') + y.to_bytes(32, 'big')

def hash160(b):
    h = hashlib.new('ripemd160')
    h.update(hashlib.sha256(b).digest())
    return h.digest()

B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58check(payload):
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    data = payload + chk
    n = int.from_bytes(data, 'big')
    s = ''
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    for b in data:
        if b == 0: s = '1' + s
        else: break
    return s

def mnemonic_to_seed(mnemonic, passphrase=''):
    return hashlib.pbkdf2_hmac('sha512', mnemonic.encode(), ('mnemonic'+passphrase).encode(), 2048)

def master_key(seed):
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    return int.from_bytes(I[:32], 'big'), I[32:]

def ckd_priv(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32,'big') + struct.pack('>I', i)
    else:
        data = ser_pub(point_mul(k, (Gx,Gy)), True) + struct.pack('>I', i)
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32],'big') + k) % N, I[32:]

def derive(seed, path):
    k, c = master_key(seed)
    for e in path:
        if isinstance(e, str):
            e = int(e.rstrip("'h")) + (0x80000000 if e.endswith("'") or e.endswith('h') else 0)
        k, c = ckd_priv(k, c, e)
    return k, c

def addr_p2pkh(pub):
    return b58check(b'\x00' + hash160(pub))

def addr_p2sh_p2wpkh(pub):
    sc = b'\x00\x14' + hash160(pub)
    return b58check(b'\x05' + hash160(sc))
