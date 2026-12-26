import re,hashlib,time
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator,Bip44,Bip44Coins,Bip44Changes,Bip32Slip10Secp256k1
from bip_utils import P2PKHAddrEncoder
WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
T='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'; AP=chr(0x2019)
low=[w.lower() for w in re.findall("[A-Za-z]+(?:['"+AP+"][A-Za-z]+)*", open('body_apos.txt').read())]
n=len(low)

def dstr(x,dec):
    # 把坐标写成指定小数位，去掉小数点，保留补零
    s=('%.*f'%(dec,abs(x)))
    ip,fr=s.split('.')
    return ip+fr

def keys_for(lat,lon):
    ks=set()
    li=len(str(int(abs(lat)))); oi=len(str(int(abs(lon))))
    # 尝试让总位数=12：lat 小数 ld, lon 小数 od
    for ld in range(1,8):
        for od in range(1,8):
            if li+ld + oi+od == 12:
                ks.add(dstr(lat,ld)+dstr(lon,od))
                ks.add(dstr(lon,od)+dstr(lat,ld))  # 交换
    return ks

landmarks={
 # 青岛
 'qd_center':(36.0671,120.3826),'qd_zhanqiao':(36.0644,120.3147),'qd_station':(36.0648,120.3147),
 'qd_cathedral':(36.0671,120.3157),'qd_may4th':(36.0647,120.3842),'qd_badaguan':(36.0525,120.3382),
 'qd_laoshan':(36.1333,120.4667),'qd_xinhaoshan':(36.0629,120.3150),'qd_xiaoyushan':(36.0639,120.3175),
 'qd_zhongshan':(36.0664,120.3145),'qd_taidong':(36.0795,120.3552),'qd_huangdao':(35.9600,120.1800),
 # 台湾
 'tw_taipei101':(25.0339,121.5648),'tw_taipei':(25.0330,121.5654),'tw_kaohsiung':(22.6273,120.3014),
 'tw_taichung':(24.1477,120.6736),'tw_tainan':(22.9997,120.2270),'tw_keelung':(25.1276,121.7392),
 # 加拿大
 'ca_toronto':(43.6532,79.3832),'ca_montreal':(45.5017,73.5673),'ca_ottawa':(45.4215,75.6972),
 'ca_vancouver':(49.2827,123.1207),'ca_quebec':(46.8139,71.2080),
 # 金额派生纬度
 'amt_shanghai':(31.2463,121.4737),'amt_suzhou':(31.2463,120.5853),'amt_wuxi':(31.2463,120.3119),
 'amt_nanjing':(31.2463,118.7969),'amt_qd':(31.2463,120.3826),
}
keys=set()
for name,(la,lo) in landmarks.items():
    for k in keys_for(la,lo):
        keys.add(k)
print('坐标钥匙',len(keys),flush=True)
phrases={}; t0=time.time()
for K in sorted(keys):
    d=[int(c) for c in K]; pos=[10*i+d[i] for i in range(12)]
    if max(pos)>n-1: continue
    for s in range(n-119):
        ws=[low[s+p] for p in pos]
        if not all(w in IDX for w in ws): continue
        v=0
        for w in ws: v=(v<<11)|IDX[w]
        if (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)!=(v&0xF): continue
        ph=' '.join(ws)
        phrases.setdefault(ph,(K,s))
print('找到合法校验和的短语：',len(phrases),'耗时%.1fs'%(time.time()-t0))
for ph,(K,s) in phrases.items():
    print('  key=%s 起点=%d  %s'%(K,s,ph))
    sd=Bip39SeedGenerator(ph).Generate('')
    for tag,fn in [('BIP44',lambda: Bip44.FromSeed(sd,Bip44Coins.BITCOIN).Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT)),
                    ('Elec',lambda: Bip32Slip10Secp256k1.FromSeed(sd))]:
        try:
            if tag=='BIP44':
                root=fn()
                hit=any(root.AddressIndex(i).PublicKey().ToAddress()==T for i in range(10))
            else:
                root=fn(); hit=any(P2PKHAddrEncoder.EncodeKey(root.ChildKey(0).ChildKey(i).PublicKey().RawCompressed().ToBytes(),net_ver=b'\x00')==T for i in range(10))
            if hit: print('    !!! 命中托管地址 (%s)'%tag)
        except Exception as e:
            pass
