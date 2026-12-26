# -*- coding: utf-8 -*-
import re,hashlib,sys
import scan_step as SS
bip=SS.bip; BI=SS.bip_index; TARGET=SS.TARGET

def toks(fn):
    t=open(fn).read()
    return [w for w in (re.sub(r'^[^a-z]+|[^a-z]+$','',x.lower()) for x in t.split()) if w]
FILES=['body.txt','article.txt','words.txt','text_hp.txt','rss_clean.txt','fulltext.txt']
TOK={fn:toks(fn) for fn in FILES}
RAW={fn:open(fn).read() for fn in FILES}
art=open('article.html',encoding='utf-8',errors='ignore').read()
addr='1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
priv='E9873D79C6D87DC0FB6A5778633389F4453213303DA61F20BD67FC233AA33262'
SRC={
 'addr':addr,'priv':priv,'title':'Wealth in Poetry','title2':'Securing Wealth in Poetry',
 'sub':'What if you could embed your net worth in a story?',
 'author':'Trithemius','pub':'Coinmonks','postid':'d8eb43a02254',
 'phones':'269182225457086100113116','gps':'388906770044','nullmsg':'Send Lawyers, Guns, and Money',
 'hoe':'witch collapse practice feed shame open despair creek road again ice least',
 'ex1':'faint lonely scale gate camera shoulder adult game medal language a payment',
 'ex2':'asset trial load escape symbol story bomb picnic river aerobic mystery honey',
}
for fn in FILES:
    SRC['raw.'+fn]=RAW[fn]
    SRC['w.'+fn]=' '.join(TOK[fn])
SRC['html']=art

def ck(idx):
    x=0
    for i in idx: x=(x<<11)|i
    return (hashlib.sha256((x>>4).to_bytes(16,'big')).digest()[0]>>4)==(x&0xF)

def tryvec(vec,tag):
    for fn,T in TOK.items():
        N=len(T)
        if min(vec)<0 or max(vec)>=N: continue
        w=[T[p] for p in vec]
        if all(x in bip for x in w):
            idx=[BI[x] for x in w]
            if ck(idx):
                print('CK',tag,fn,w,flush=True)
                for a in SS.addrs_for(idx):
                    if a==TARGET: print('***TARGET***',tag,fn,w); sys.exit()

cnt=0
for name,s in SRC.items():
    for alg in ('sha256','sha1','md5','sha512','blake2b','blake2s'):
        try: h=getattr(hashlib,alg)(s.encode()).digest()
        except Exception: continue
        for tag,b in (('f',h[:12]),('l',h[-12:])):
            for mode in ('mod','scale'):
                for fn,T in TOK.items():
                    N=len(T)
                    vec=[(x%N) if mode=='mod' else (x*N//256) for x in b]
                    tryvec(vec,f'{name}|{alg}|{tag}|{mode}'); cnt+=1
        # 2-byte chunks
        for endian in ('big','little'):
            for start in (0,1):
                chunks=[int.from_bytes(h[i:i+2],endian) for i in range(start,len(h)-1,2)]
                for mode in ('mod','scale'):
                    for fn,T in TOK.items():
                        N=len(T)
                        for off in (0,1):
                            vec=[(c%N) if mode=='mod' else (c*N//65536) for c in chunks[off:off+12]]
                            if len(vec)==12: tryvec(vec,f'{name}|{alg}|2b{endian}{start}|{mode}|{off}'); cnt+=1
        # 11-bit chunks from int
        v=int.from_bytes(h[:33],'big') if len(h)>=33 else int.from_bytes(h,'big')
        bits=bin(v)[2:].zfill(264)
        chunks=[int(bits[i:i+11],2) for i in range(0,264,11)]
        for mode in ('mod','scale'):
            for fn,T in TOK.items():
                N=len(T)
                vec=[(c%N) if mode=='mod' else (c*N//2048) for c in chunks[:12]]
                tryvec(vec,f'{name}|{alg}|11bit|{mode}'); cnt+=1
print('done',cnt)
