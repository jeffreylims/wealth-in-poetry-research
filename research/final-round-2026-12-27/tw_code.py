#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
华语/台湾语言指纹编码补遗（有界、非盲爆）。
作者被判断为华语背景；此前 hunt.py 只覆盖简体电报码与 GB2312 区位。
本脚本补齐：
  1) kTaiwanTelegraph / kMainlandTelegraph（繁简自动，权威 Unihan）
  2) Big5 字节十进制（台湾 1949 后主流编码；繁体“臺灣/寶”等 GB2312 缺失）
  3) 拼音 T9 电话键盘数字（作者若用拼音词构造号码的推测分支，明确无作者校准）
定位/派生口径与已认证流程一致：
  GPS pos_i = d_i + round(i*N/12)，N=120 全滑窗 + 语料全长段首
  TEL  数字串最短严格递增贪心切 12 位
派生：BIP39 checksum -> BIP44/49/84 ext/change idx0-5，统一比公钥 hash160；
      old-Electrum 全词 -> 100k stretch 压缩/未压缩 P2PKH。
目标 1K4ezpLybootYF23TM4a8Y4NyP7auysnRo。
"""
import re, os, glob, hashlib, time, json
from mnemonic import Mnemonic
from bip_utils import Bip39SeedGenerator, Bip44, Bip49, Bip84, Bip44Coins, Bip49Coins, Bip84Coins, Bip44Changes
import ecdsa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
TARGET_H = bytes.fromhex('c6233aeb3a50a70b82fcd88d69b5f1a3ec6e355a')
AP = "’'"

# ---------- 语料 ----------
blocks = open(os.path.join(ROOT, 'final-round/blocks.txt'), encoding='utf-8').read().split('\n')
def tokenize(s, digits):
    pat = r"[A-Za-z0-9]+(?:["+AP+r"][A-Za-z]+)*" if digits else r"[A-Za-z]+(?:["+AP+r"][A-Za-z]+)*"
    return [w.lower() for w in re.findall(pat, s)]
def build(a,b,digits):
    w=[]; starts={0}
    for k in range(a,b+1):
        tw=tokenize(blocks[k],digits); starts.add(len(w)); w+=tw
    return w, sorted(starts)
CORP={}
for dig in (False,True):
    CORP[f'grandpa_d{int(dig)}']=build(20,28,dig)
    CORP[f'full_d{int(dig)}']=build(20,74,dig)

WL=Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
src=open(os.path.join(ROOT,'old_mnemonic.py')).read()
mm=re.search(r'_words\s*=\s*\((.*?)\)\s*\n\n',src,re.S)
EL=re.findall(r'"([a-z]+)"',mm.group(1)); EIDX={w:i for i,w in enumerate(EL)}; EN=len(EL)
ORDER=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# ---------- Unihan 电报码 ----------
TELE={}
for f in glob.glob(os.path.join(ROOT,'unihan','*.txt'))+[os.path.join(ROOT,'unihan.txt')]:
    if not os.path.exists(f): continue
    for line in open(f,encoding='utf-8',errors='ignore'):
        if line.startswith('U+') and ('Telegraph' in line):
            p=line.rstrip('\n').split('\t')
            if len(p)>=3 and p[1] in ('kTaiwanTelegraph','kMainlandTelegraph'):
                ch=chr(int(p[0][2:],16)); code=p[2].split()[0]
                if code.isdigit(): TELE.setdefault(ch,code.zfill(4))

def tele(s): return ''.join(TELE.get(c,'') for c in s)
def big5(s):
    o=''
    for c in s:
        try: o+=''.join('%03d'%b for b in c.encode('big5'))
        except Exception: pass
    return o
T9={'a':'2','b':'2','c':'2','d':'3','e':'3','f':'3','g':'4','h':'4','i':'4',
    'j':'5','k':'5','l':'5','m':'6','n':'6','o':'6','p':'7','q':'7','r':'7','s':'7',
    't':'8','u':'8','v':'8','w':'9','x':'9','y':'9','z':'9'}
def t9py(p): return ''.join(T9.get(c,'') for c in p.lower() if c.isalpha())

WORDS=["臺灣","台灣","臺北","台北","高雄","基隆","臺中","台中","臺南","台南","桃園","桃园",
       "青島","青岛","元寶","元宝","金元寶","金元宝","銀元寶","银元宝","爺爺","爷爷","祖父",
       "祖母","母親","母亲","家鄉","家乡","祖籍","故鄉","故乡","中國","中国","大陸","大陆",
       "加拿大","溫哥華","温哥华","多倫多","多伦多","津巴布韋","津巴布韦","委內瑞拉","委内瑞拉",
       "遷徙","迁徙","難民","难民","黃金","黄金","白銀","白银","錢","钱"]
PINYIN=["taiwan","taipei","qingdao","gaoxiong","jilong","taizhong","tainan","taoyuan",
        "yuanbao","jinyuanbao","yeye","zufu","muqin","jiaxiang","zuji","zhongguo","dalu",
        "jianada","wengehua","duolunduo","huangjin","baiyin"]

keys12={}; keyslong={}
def add(s,src):
    s=re.sub(r'\D','',s or '')
    if len(s)>=12:
        keyslong.setdefault(s,src)
        for i in range(len(s)-11): keys12.setdefault(s[i:i+12],src+f'[{i}:{i+12}]')
        r=s[::-1]
        for i in range(len(r)-11): keys12.setdefault(r[i:i+12],src+'rev')
for w in WORDS:
    add(tele(w),'tele:'+w)
    add(big5(w),'big5:'+w)
for p in PINYIN:
    add(t9py(p),'t9py:'+p)
# 组合（迁徙路线）
for a,b in [("青島","臺灣"),("青岛","台湾"),("臺灣","加拿大"),("台湾","加拿大"),
            ("青島","加拿大"),("金元寶","臺灣"),("金元宝","台湾"),("爺爺","母親")]:
    add(tele(a)+tele(b),f'tele:{a}+{b}')
    add(big5(a)+big5(b),f'big5:{a}+{b}')

# ---------- 派生 ----------
def h160(pub): return hashlib.new('ripemd160',hashlib.sha256(pub).digest()).digest()
def b39ok(ws):
    if any(w not in IDX for w in ws): return False
    v=0
    for w in ws: v=(v<<11)|IDX[w]
    return (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF)
def eldec(ws):
    if any(w not in EIDX for w in ws): return None
    hx=''
    for i in range(4):
        a,b,c=EIDX[ws[3*i]],EIDX[ws[3*i+1]],EIDX[ws[3*i+2]]
        x=a+EN*((b-a)%EN)+EN*EN*((c-b)%EN)
        if x>=2**32: return None
        hx+='%08x'%x
    return hx
def check_bip39(ws):
    ph=' '.join(ws); sd=Bip39SeedGenerator(ph).Generate('')
    for pur,Cls,Coin in [(44,Bip44,Bip44Coins.BITCOIN),(49,Bip49,Bip49Coins.BITCOIN),(84,Bip84,Bip84Coins.BITCOIN)]:
        try: root=Cls.FromSeed(sd,Coin).Purpose().Coin().Account(0)
        except Exception: continue
        for chg in (Bip44Changes.CHAIN_EXT,Bip44Changes.CHAIN_INT):
            try: ch=root.Change(chg)
            except Exception: continue
            for i in range(6):
                try: pub=ch.AddressIndex(i).PublicKey().RawCompressed().ToBytes()
                except Exception: continue
                if h160(pub)==TARGET_H: return f'BIP39 m/{pur} c{int(chg)} i{i} {ph}'
    return None
def check_el(hx):
    seed=hx.encode(); x=seed
    for _ in range(100000): x=hashlib.sha256(x+seed).digest()
    master=int.from_bytes(x,'big')
    vk=ecdsa.SigningKey.from_secret_exponent(master,curve=ecdsa.SECP256k1).verifying_key
    mpk=vk.to_string()
    for chg in (0,1):
        for n in range(6):
            z=hashlib.sha256(hashlib.sha256(("%d:%d:"%(n,chg)).encode()+mpk).digest()).digest()
            se=(master+int.from_bytes(z,'big'))%ORDER
            sk=ecdsa.SigningKey.from_secret_exponent(se,curve=ecdsa.SECP256k1).verifying_key
            raw=sk.to_string()
            comp=(b'\x02' if raw[-1]%2==0 else b'\x03')+raw[:32]
            for pub in (comp,b'\x04'+raw):
                if h160(pub)==TARGET_H: return f'ELECTRUM-OLD c{chg} n{n}'
    return None

def gps_pos(digs,N):
    if len(digs)!=12: return None
    p=[int(digs[i])+round(i*N/12) for i in range(12)]
    return p if all(p[i]<p[i+1] for i in range(11)) else None
def tel_pos(ds):
    pos=[];prev=-1;i=0;L=len(ds)
    while i<L:
        j=i+1
        while j<=L:
            v=int(ds[i:j])
            if v>prev: break
            j+=1
        if j>L: return None
        pos.append(v);prev=v;i=j
    return pos if len(pos)==12 else None

def main():
    t0=time.time(); tested=0; near=0; hits=[]
    print(f'电报字库={len(TELE)} GPS12钥匙={len(keys12)} 长串={len(keyslong)}')
    for cn,(W,starts) in CORP.items():
        L=len(W)
        for N in {120,L}:
            ss=range(0,L-N+1) if N==120 else starts
            for S in ss:
                for key,src in keys12.items():
                    p=gps_pos(key,N)
                    if not p or S+p[-1]>=L: continue
                    ws=[W[S+x] for x in p]
                    if b39ok(ws):
                        tested+=1; r=check_bip39(ws)
                        if r: hits.append((cn,S,'GPS',src,key,r)); print('!!!HIT',hits[-1])
                    else:
                        hx=eldec(ws)
                        if hx:
                            tested+=1; r=check_el(hx)
                            if r: hits.append((cn,S,'GPS-EL',src,key,r)); print('!!!HIT',hits[-1])
                        elif sum(w in IDX or w in EIDX for w in ws)>=10: near+=1
        for key,src in keyslong.items():
            p=tel_pos(key)
            if not p: continue
            mx=p[-1]
            for S in range(0,L-mx):
                ws=[W[S+x] for x in p]
                if b39ok(ws):
                    tested+=1; r=check_bip39(ws)
                    if r: hits.append((cn,S,'TEL',src,key[:32],r)); print('!!!HIT',hits[-1])
                else:
                    hx=eldec(ws)
                    if hx:
                        tested+=1; r=check_el(hx)
                        if r: hits.append((cn,S,'TEL-EL',src,key[:32],r)); print('!!!HIT',hits[-1])
                    elif sum(w in IDX or w in EIDX for w in ws)>=10: near+=1
        print(f'  {cn} Ndone {time.time()-t0:.0f}s tested={tested} near={near} hits={len(hits)}',flush=True)
    print(f'=== TW DONE tested={tested} near={near} hits={len(hits)} {time.time()-t0:.0f}s ===')
    json.dump(hits,open(os.path.join(ROOT,'final-round/tw_hits.json'),'w'),ensure_ascii=False,indent=1)
if __name__=='__main__': main()
