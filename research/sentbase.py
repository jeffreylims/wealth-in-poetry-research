# -*- coding: utf-8 -*-
"""句子/段落基址映射：用示例元组/数字串当句号/段号/词号，生成 12 位置向量。"""
import re, hashlib, itertools, sys
import scan_step as SS
bip_list=SS.bip_list; bip_index=SS.bip_index; bip=SS.bip; TARGET=SS.TARGET

def toks(fn):
    t=open(fn).read()
    return [w for w in (re.sub(r'^[^a-z]+|[^a-z]+$','',x.lower()) for x in t.split()) if w]

FILES=['body.txt','article.txt','words.txt','fulltext.txt','text_hp.txt','rss_clean.txt']
P1=[2,6,9,18,22,25,45,70,86,100,113,116]
P2=[3,18,28,39,40,56,67,77,80,90,104,114]
dV1=[2,6,9,1,8,2,2,2,5,4,5,7]
dC=[0,8,6,1,0,0,1,1,3,1,1,6]
gps=[3,8,8,9,0,6,7,7,0,0,4,4]
TUPLES={'P1':P1,'P2':P2,'dV1':dV1,'dC':dC,'gps':gps}

def ck(idx12):
    x=0
    for i in idx12: x=(x<<11)|i
    e=x>>4; w=x&0xF
    return (hashlib.sha256(e.to_bytes(16,'big')).digest()[0]>>4)==w

def check_vec(vec, tag, T, stats):
    for fn in FILES:
        TOK=None
        for s in (-1,0,1):
            pos=[p-1+s for p in vec]
            if min(pos)<0 or max(pos)>=len(T): continue
            w=[T[p] for p in pos]
            stats[0]+=1
            if all(x in bip for x in w):
                idx=[bip_index[x] for x in w]
                if ck(idx):
                    print('CK',tag,fn,s,w,flush=True)
                    for a in SS.addrs_for(idx):
                        stats[1]+=1
                        if a==TARGET:
                            print('***TARGET***',tag,fn,s,' '.join(w)); sys.exit(0)

stats=[0,0]
for fn in FILES:
    t=open(fn).read()
    W=toks(fn)
    paras=[p.strip() for p in t.split('\n') if p.strip()]
    ptc=[]; pstart=[]; c=0
    for p in paras:
        pw=toks.__call__ if False else None
        words=[w for w in (re.sub(r'^[^a-z]+|[^a-z]+$','',x.lower()) for x in p.split()) if w]
        ptc.append(words); pstart.append(c); c+=len(words)
    # sentences via regex on raw text
    sents=[s for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
    stc=[]; sstart=[]; c=0
    for s in sents:
        sw=[w for w in (re.sub(r'^[^a-z]+|[^a-z]+$','',x.lower()) for x in s.split()) if w]
        stc.append(sw); sstart.append(c); c+=len(sw)
    for tn,T in TUPLES.items():
        # (a) sentence i (1..12) -> T_i-th word
        for mode in ('fixed_i','tuple_i'):
            for rev in (False,False):
                pass
        def emit(v, tag):
            if len(v)==12: check_vec(v,tag,W,stats)
        # sentence i (i=1..12) word T_i
        v=[]
        for i in range(12):
            si=i; wi=T[i]-1
            if si<len(stc) and 0<=wi<len(stc[si]): v.append(sstart[si]+wi)
            else: v=None; break
        if v: emit(v,f'{tn}.sent_i_word')
        # sentence i word i (goto T_i as sentence)
        v=[]
        for i in range(12):
            si=T[i]-1; wi=i
            if 0<=si<len(stc) and wi<len(stc[si]): v.append(sstart[si]+wi)
            else: v=None; break
        if v: emit(v,f'{tn}.sent_T_word_i')
        # sentence T_i first / last word
        for which in ('first','last'):
            v=[]
            for i in range(12):
                si=T[i]-1
                if 0<=si<len(stc) and stc[si]:
                    wi=0 if which=='first' else len(stc[si])-1
                    v.append(sstart[si]+wi)
                else: v=None;break
            if v: emit(v,f'{tn}.sent_T_{which}')
        # sentence i start + T_i
        v=[]
        for i in range(12):
            if i<len(sstart):
                p=sstart[i]+T[i]-1
                if p<len(W): v.append(p)
                else: v=None;break
            else: v=None;break
        if v: emit(v,f'{tn}.sentstart_i_plus_T')
        # paragraph rules
        v=[]
        for i in range(12):
            si=i if i<len(ptc) else None
            wi=T[i]-1
            if si is not None and 0<=wi<len(ptc[si]): v.append(pstart[si]+wi)
            else: v=None;break
        if v: emit(v,f'{tn}.para_i_wordT')
        v=[]
        for i in range(12):
            si=T[i]-1; wi=i
            if 0<=si<len(ptc) and wi<len(ptc[si]): v.append(pstart[si]+wi)
            else: v=None;break
        if v: emit(v,f'{tn}.paraT_word_i')
        for which in ('first','last'):
            v=[]
            for i in range(12):
                si=T[i]-1
                if 0<=si<len(ptc) and ptc[si]:
                    wi=0 if which=='first' else len(ptc[si])-1
                    v.append(pstart[si]+wi)
                else: v=None;break
            if v: emit(v,f'{tn}.paraT_{which}')
        # cumulative: position = sum(wordcounts of first T_i paragraphs)
        cum=[0]
        for p in ptc: cum.append(cum[-1]+len(p))
        v=[cum[T[i]] if T[i]<len(cum) else None for i in range(12)]
        if all(x is not None and x<len(W) for x in v): emit(v,f'{tn}.cumpara')
print('sentbase done',stats)
