import itertools, hashlib, sys
import coincurve
import btcderive as B

words = open('words.txt').read().split()
bip_list = open('english.txt').read().split()
bip_index = {w: i for i, w in enumerate(bip_list)}
bip = set(bip_list)
N = len(words)
TARGET = "1K4ezpLybootYF23TM4a8Y4NyP7auysnRo"

def checksum_ok(idx12):
    x = 0
    for i in idx12:
        x = (x << 11) | i
    entropy = x >> 4
    want = x & 0xF
    h = hashlib.sha256(entropy.to_bytes(16, 'big')).digest()[0] >> 4
    return h == want

def addrs_for(idx12):
    m = ' '.join(bip_list[i] for i in idx12)
    seed = B.mnemonic_to_seed(m, '')
    k = fast_derive(seed)
    pub = coincurve.PrivateKey(k.to_bytes(32, 'big')).public_key.format(compressed=True)
    return [B.addr_p2pkh(pub)]

def windows(S, off):
    ws = []
    for k in range(12):
        base = S * k + off
        cand = [i for i in range(base, min(base + 10, N)) if words[i] in bip]
        if not cand:
            return None
        ws.append(cand)
    return ws

def main(smin, smax):
    total = 0
    hits = 0
    checked = 0
    for S in range(smin, smax + 1):
        for off in (0, 1):
            ws = windows(S, off)
            if not ws:
                continue
            for combo in itertools.product(*ws):
                total += 1
                idx12 = [bip_index[words[p]] for p in combo]
                if not checksum_ok(idx12):
                    continue
                checked += 1
                for a in addrs_for(idx12):
                    if a == TARGET:
                        print("HIT", S, off, combo, [words[p] for p in combo])
                        print(' '.join(bip_list[i] for i in idx12))
                        sys.exit(0)
    print("done", smin, smax, "total", total, "checksum_pass", checked)


import hmac, struct
_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = b'Bitcoin seed'

def _ckd(k_int, c, i):
    if i >= 0x80000000:
        data = b'\x00' + k_int.to_bytes(32, 'big') + struct.pack('>I', i)
    else:
        data = coincurve.PrivateKey(k_int.to_bytes(32, 'big')).public_key.format(compressed=True) + struct.pack('>I', i)
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], 'big') + k_int) % _N, I[32:]

def fast_derive(seed):
    I = hmac.new(_G, seed, hashlib.sha512).digest()
    k, c = int.from_bytes(I[:32], 'big'), I[32:]
    for i in (0x80000000 + 44, 0x80000000, 0x80000000, 0, 0):
        k, c = _ckd(k, c, i)
    return k


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]))
