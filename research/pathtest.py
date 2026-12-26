import re,hashlib,itertools,time,json,os
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator,Bip44,Bip44Coins,Bip44Changes,Bip32Slip10Secp256k1
WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}; AP=chr(0x2019)
low=[w.lower() for w in re.findall("[A-Za-z]+(?:['"+AP+"][A-Za-z]+)*", open('body_apos.txt').read())]
T='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
def chk(ws):
    v=0
    for w in ws: v=(v<<11)|IDX[w]
    return (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF)
# 提取祖父故事(0-571)所有合法短语+钥匙
phrases={}
for s in range(0,452):
    blk=[]
    for i in range(12):
        idxs=[d for d in range(10) if low[s+10*i+d] in IDX]
        if not idxs: break
        blk.append(idxs)
    else:
        for combo in itertools.product(*blk):
            ws=[low[s+10*i+combo[i]] for i in range(12)]
            if chk(ws):
                ph=' '.join(ws)
                key=''.join(str(c) for c in combo)
                if ph not in phrases: phrases[ph]=(key,s)
print('祖父故事合法短语',len(phrases),flush=True)
# 测试派生路径
t0=time.time(); hits=[]; cnt=0
for ph,(key,s) in phrases.items():
    sd=Bip39SeedGenerator(ph).Generate('')
    # BIP44 外链0-999 + 找零0-999
    for chg,lim in [(0,1000),(1,1000)]:
        acct=Bip44.FromSeed(sd,Bip44Coins.BITCOIN).Purpose().Coin().Account(0)
        ext=acct.Change(Bip44Changes.CHAIN_EXT if chg==0 else Bip44Changes.CHAIN_INT)
        for i in range(lim):
            if ext.AddressIndex(i).PublicKey().ToAddress()==T:
                hits.append((ph,key,s,f'BIP44 chg{chg} idx{i}'))
    # Electrum m/0, m/1 0-999
    for chg,lim in [(0,1000),(1,1000)]:
        root=Bip32Slip10Secp256k1.FromSeed(sd)
        c=root.ChildKey(chg)
        for i in range(lim):
            from bip_utils import P2PKHAddrEncoder
            a=P2PKHAddrEncoder.EncodeKey(c.ChildKey(i).PublicKey().RawCompressed().ToBytes(),net_ver=b'\x00')
            if a==T:
                hits.append((ph,key,s,f'Electrum m/{chg} idx{i}'))
    cnt+=1
    if cnt%500==0: print('进度',cnt,'/',len(phrases),'命中',len(hits),'%.0fs'%(time.time()-t0),flush=True)
print('完成. 命中',len(hits),'耗时%.0fs'%(time.time()-t0))
for h in hits[:20]: print('  HIT:',h)
json.dump(hits,open('pathtest_hits.json','w'))
