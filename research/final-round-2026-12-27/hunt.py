#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wealth in Poetry — 确定性钥匙收口扫描（非盲爆）
权威词序列: 2019 mhtml DOM 块20-29(祖父故事) + 块20-74(正文), 双数字口径。
校准: EX1 电话贪心 -> faint...payment ; EX2 N=120 -> asset...honey (已零误差)。
方法:
  GPS  pos_i = round(i*N/12)+d_i  (N=120 时等价作者原文 10i+d)
  TEL  数字串从左到右贪心切为严格递增绝对位置(EX1 校准)
钥匙: 文章/链上/中文电报区位/地理坐标 等一切 2019-02-11 前后已知数字。
派生: 目标是 legacy P2PKH, 只有 BIP44(m/44'/0'/0'/0|1/i, 压缩公钥)
      与 old-Electrum v1(stretch 100k + sha256d 序列, 压缩/未压缩) 可能产生 1 地址;
      BIP49/84 为 3/bc1 地址, 数学上不可能等于目标, 不跑。
"""
import re, hashlib, itertools, sys, time, json
import ecdsa
from mnemonic import Mnemonic
from bip_utils import (Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes,
                       P2PKHAddrEncoder)

T = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
AP = "’'"
LOG = open('final-round/hunt.log', 'w', buffering=1)
def out(*a):
    s=' '.join(str(x) for x in a); print(s); LOG.write(s+'\n')

# ---------- 词序列 ----------
blocks = open('final-round/blocks.txt', encoding='utf-8').read().split('\n')
def tokenize(s, digits):
    pat = r"[A-Za-z0-9]+(?:["+AP+r"][A-Za-z]+)*" if digits else r"[A-Za-z]+(?:["+AP+r"][A-Za-z]+)*"
    return [w.lower() for w in re.findall(pat, s)]

def build(a, b, digits):
    w=[]; bounds=[]
    for k in range(a,b+1):
        tw=tokenize(blocks[k], digits)
        bounds.append((k,len(w),len(w)+len(tw)))
        w+=tw
    return w,bounds

CORPORA = {}
for dig in (False, True):
    gw,gb = build(20,28,dig)   # 严格祖父故事, 止于 never saw mother
    fw,fb = build(20,74,dig)   # 全部正文(含方法/示例/结尾)
    CORPORA[f'grandpa_d{int(dig)}'] = (gw,gb)
    CORPORA[f'full_d{int(dig)}']    = (fw,fb)

# ---------- 词表 ----------
WL = Mnemonic('english').wordlist; IDX={w:i for i,w in enumerate(WL)}
src=open('old_mnemonic.py').read()
mm=re.search(r'_words\s*=\s*\((.*?)\)\s*\n\n', src, re.S)
EL=re.findall(r'"([a-z]+)"', mm.group(1)); EIDX={w:i for i,w in enumerate(EL)}; EN=len(EL)
ORDER=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def b39_check(ws):
    if any(w not in IDX for w in ws): return False
    v=0
    for w in ws: v=(v<<11)|IDX[w]
    return (hashlib.sha256((v>>4).to_bytes(16,'big')).digest()[0]>>4)==(v&0xF)

def el_decode(ws):
    if any(w not in EIDX for w in ws): return None
    out=''
    for i in range(4):
        a,b,c=EIDX[ws[3*i]],EIDX[ws[3*i+1]],EIDX[ws[3*i+2]]
        x=a+EN*((b-a)%EN)+EN*EN*((c-b)%EN)
        if x>=2**32: return None
        out+='%08x'%x
    return out

def b44_addrs(phrase):
    sd=Bip39SeedGenerator(phrase).Generate('')
    root=Bip44.FromSeed(sd,Bip44Coins.BITCOIN).Purpose().Coin().Account(0)
    for chg in (Bip44Changes.CHAIN_EXT,Bip44Changes.CHAIN_INT):
        c=root.Change(chg)
        for i in range(12):
            yield f'b44/{0 if chg==Bip44Changes.CHAIN_EXT else 1}/{i}', c.AddressIndex(i).PublicKey().ToAddress()

def el_addrs(hexseed):
    seed=hexseed.encode()
    x=seed
    for _ in range(100000): x=hashlib.sha256(x+seed).digest()
    master=int.from_bytes(x,'big')
    vk=ecdsa.SigningKey.from_secret_exponent(master,curve=ecdsa.SECP256k1).verifying_key
    mpk=vk.to_string()
    for chg in (0,1):
        for n in range(12):
            seq=hashlib.sha256(hashlib.sha256(("%d:%d:"%(n,chg)).encode()+mpk).digest()).digest()
            se=(master+int.from_bytes(seq,'big'))%ORDER
            sk=ecdsa.SigningKey.from_secret_exponent(se,curve=ecdsa.SECP256k1).verifying_key
            raw=sk.to_string()
            comp=(b'\x02' if raw[-1]%2==0 else b'\x03')+raw[:32]
            for tag,pub in (('c',comp),('u',b'\x04'+raw)):
                h=hashlib.new('ripemd160',hashlib.sha256(pub).digest()).digest()
                yield f'el{tag}/{chg}/{n}', P2PKHAddrEncoder.EncodeKey(pub,net_ver=b'\x00')

hits=[]; tested_phrases=0; near=0
def consider(cname, S, pos, ws, key, method):
    global tested_phrases, near
    # BIP39
    if b39_check(ws):
        tested_phrases+=1
        ph=' '.join(ws)
        for path,a in b44_addrs(ph):
            if a==T:
                hits.append(('BIP39',cname,S,method,key,path,ph)); out('!!! HIT BIP39',cname,S,method,key,path,ph)
        return 'b39'
    # Electrum v1: 12 词全在老词表且可解码
    hx=el_decode(ws)
    if hx:
        tested_phrases+=1
        ph=' '.join(ws)
        for path,a in el_addrs(hx):
            if a==T:
                hits.append(('EL',cname,S,method,key,path,ph)); out('!!! HIT EL',cname,S,method,key,path,ph)
        return 'el'
    # 近失: >=10 词在任一表
    nb=sum(w in IDX for w in ws); ne=sum(w in EIDX for w in ws)
    if max(nb,ne)>=10:
        near+=1
        out(f'  near {max(nb,ne)}/12 {cname} S={S} {method} {key}: {ws}')
    return None

# ---------- 位置规则 ----------
def gps_pos(digs, N):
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

# ---------- 钥匙库 ----------
TELE=dict("青7230 岛1497 台0669 湾3494 北0554 加0502 拿2169 大1129 中0022 国0948 陆7120 祖4371 籍4694 故2399 乡6763 家1367 元0337 宝1405 黄7806 金6855 白4101 银6892 爷3639 母3018 亲6024 省4164 市1579 港3263".split() and [(a[:1],a[1:]) for a in "青7230 岛1497 台0669 湾3494 北0554 加0502 拿2169 大1129 中0022 国0948 陆7120 祖4371 籍4694 故2399 乡6763 家1367 元0337 宝1405 黄7806 金6855 白4101 银6892 爷3639 母3018 亲6024 省4164 市1579 港3263".split()])
def tele(s): return ''.join(TELE[c] for c in s if c in TELE)
def gb(s):
    o=''
    for c in s:
        try:
            b=c.encode('gb2312'); o+='%02d%02d'%(b[0]-0xA0,b[1]-0xA0)
        except: pass
    return o

keys12={}   # 12位 GPS
keyslong={} # 任意长 电话
def add12(s,src):
    s=re.sub(r'\D','',s)
    if len(s)==12: keys12.setdefault(s,src)
    elif len(s)>12:
        for i in range(len(s)-11): keys12.setdefault(s[i:i+12],src+f'[{i}:{i+12}]')
def addlong(s,src):
    s=re.sub(r'\D','',s)
    if len(s)>=12: keyslong.setdefault(s,src)

# 文章/时间/链上
scalars=['1606','2000','1930','1920','221','206','2018','300','1877','1880','2009',
 '269182225457','086100113116','269182225457086100113116','21493021','388906770044',
 '250','33','11','3050269','74361','3124630','03124630',
 '201902101447','1549810031','562454','201904081737','1554745056','570781',
 'E9873D79C6D87DC0FB6A5778633389F4453213303DA61F20BD67FC233AA33262']
for s in scalars:
    add12(s,'num:'+s[:24]); addlong(s,'num:'+s[:24])
# 地址/txid base58/hex 去字母后数字(弱)
for s in [T,'0a9ddd15961d507d77cd281c230151ea5980be24e4a22ceb38f3c78737f9f60c',
          'b3c9d8cc52234419642edf6824b1d004e0873432cd4b9e127bf557cfc9990dcf']:
    d=re.sub(r'\D','',s)
    add12(d,'digits:'+s[:10]); addlong(d,'digits:'+s[:10])
# 祖父故事数量串(按出现顺序)
story_nums=['193020001920','640401018255','182522120650','5105221206','404010185105']
for s in story_nums: add12(s,'story'); addlong(s,'story')
# 中文
for cn in ["金元宝","加拿大","台湾省","青岛市","青岛港","爷爷","祖籍","故乡","母亲",
           "青岛台湾","金元宝青岛","青岛金元宝","台湾金元宝","爷爷金元宝","青岛台湾加拿大"]:
    for tag,fn in (('tele',tele),('gb',gb)):
        s=fn(cn)
        if len(s)>=12:
            addlong(s,f'{tag}:{cn}')
            add12(s,f'{tag}:{cn}')
            add12(s[::-1],f'{tag}rev:{cn}')
# 坐标 (lat,lon) 十进制度; 多格式
coords={
 'Qingdao_Zhanqiao':(36.0589,120.3180),'Qingdao_Cathedral':(36.067972,120.315611),
 'Qingdao_GovMansion':(36.0646917,120.3279111),'Qingdao_Xiaoyushan':(36.0587,120.33132),
 'Qingdao_May4':(36.0612139,120.3801889),'Qingdao_Centre':(36.0671,120.3826),
 'Qingdao_Badaguan':(36.049722,120.348056),'Qingdao_Signal':(36.066111,120.326694),
 'Taipei':(25.0330,121.5654),'Kaohsiung':(22.6273,120.3014),'Keelung':(25.1276,121.7392),
 'Hualien':(23.9871,121.6015),'Tainan':(22.9997,120.2270),'Taichung':(24.1477,120.6736),
 'Vancouver':(49.2827,123.1207),'Toronto':(43.6532,79.3832),'Montreal':(45.5017,73.5673),
 'Ottawa':(45.4215,75.6972),
}
def coord_fmts(la,lo):
    la=abs(la); lo=abs(lo)
    out=set()
    def f(x,a,b):
        return ('%0'+str(a)+'d')%round(x*10**b)
    cands=[
      f(la,2,4)+f(lo,3,3),  # lat 4dp(2+4=6) lon 3dp(3+3=6)=12
      f(la,2,3)+f(lo,3,4),  # 3+4
      ('%.6f'%la).replace('.','')+('%.6f'%lo).replace('.',''),
      ('%.5f'%la).replace('.','')+('%.5f'%lo).replace('.',''),
    ]
    for c in cands:
        c=re.sub(r'\D','',c)
        if len(c)>=12:
            out.add(c[:12]); out.add(c[-12:])
    # 度分秒
    def dms(x):
        d=int(x);m=(x-d)*60;mi=int(m);s=round((m-mi)*60)
        return '%02d%02d%02d'%(d,mi,s)
    out.add(dms(la)+dms(lo))
    return [x for x in out if len(x)==12]
for name,(la,lo) in coords.items():
    for c in coord_fmts(la,lo):
        add12(c,'geo:'+name); add12(c[::-1],'georev:'+name)

out(f'钥匙: GPS12={len(keys12)} 长串/电话={len(keyslong)} 语料={list(CORPORA)}')
t0=time.time()
# ---------- 执行 ----------
for cname,(W,bounds) in CORPORA.items():
    L=len(W)
    seg_starts=sorted({0}|{b[1] for b in bounds})  # 段首锚点
    # GPS: N 取 120 与各语料全长; 起点: N=120 全滑窗 + 段首; 全长仅段首/0
    for N in {120, L}:
        starts = range(0,L-N+1) if N==120 else seg_starts
        for S in starts:
            for key,src in keys12.items():
                pos=gps_pos([int(c) for c in key],N)
                if not pos or S+pos[-1]>=L: continue
                ws=[W[S+p] for p in pos]
                consider(cname,S,pos,ws,f'{src}|{key}',f'GPS N={N}')
    # 电话法: 每长串, 贪心位置; 起点全滑窗(最大位置决定)
    for key,src in keyslong.items():
        pos=tel_pos(key)
        if not pos: continue
        mx=pos[-1]
        for S in range(0,L-mx):
            ws=[W[S+p] for p in pos]
            consider(cname,S,pos,ws,f'{src}|{key[:32]}',f'TEL mx={mx}')
    out(f'  {cname} 完成 累计派生短语={tested_phrases} near={near} hits={len(hits)} {time.time()-t0:.0f}s')

out(f'=== DONE 候选派生={tested_phrases} 近失={near} 命中={len(hits)} 用时{time.time()-t0:.0f}s ===')
json.dump(hits, open('final-round/hits.json','w'), ensure_ascii=False, indent=1)
