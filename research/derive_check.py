"""快速派生复核：给定助记词，检查常见路径的地址是否等于目标。"""
import hashlib, hmac, sys
import coincurve

B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
TARGET = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
H = lambda x: 0x80000000 + x


def h160(b):
    h = hashlib.new('ripemd160')
    h.update(hashlib.sha256(b).digest())
    return h.digest()


def b58c(p):
    ch = hashlib.sha256(hashlib.sha256(p).digest()).digest()[:4]
    n = int.from_bytes(p + ch, 'big')
    o = []
    while n:
        n, r = divmod(n, 58)
        o.append(B58[r])
    for b in p:
        if b == 0:
            o.append('1')
        else:
            break
    return ''.join(reversed(o))


def ckd(k, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k.to_bytes(32, 'big') + i.to_bytes(4, 'big')
    else:
        pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
        data = pub + i.to_bytes(4, 'big')
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k) % _N, I[32:]


PATHS = {
    'bip44_0_0': [H(44), H(0), H(0), 0, 0],
    'bip44_0_1': [H(44), H(0), H(0), 0, 1],
    'bip44_1_0': [H(44), H(1), H(0), 0, 0],
    'bip44_ch1': [H(44), H(0), H(0), 1, 0],
    'bip49': [H(49), H(0), H(0), 0, 0],
    'bip84': [H(84), H(0), H(0), 0, 0],
    'm': [],
    'm0': [0],
    'm0h': [H(0)],
    'm44h': [H(44)],
    'electrum_std': [H(44), H(0), H(0)],
}


def check(mn):
    seed = hashlib.pbkdf2_hmac('sha512', mn.encode(), b'mnemonic', 2048)
    I = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    km, cm = int.from_bytes(I[:32], 'big'), I[32:]
    found = []
    for name, path in PATHS.items():
        k, c = km, cm
        for i in path:
            k, c = ckd(k, c, i)
        for comp in (True, False):
            pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=comp)
            a = b58c(b'\x00' + h160(pub))
            if a == TARGET:
                found.append((name, comp))
    return found


if __name__ == '__main__':
    for mn in [
        'asset trial load escape symbol story bomb picnic river aerobic mystery honey',
        'witch collapse practice feed shame open despair creek road again ice least',
    ]:
        print(mn[:40], '->', check(mn))
