#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二轮：可达通道。Wayback 历史快照(作者旧主页/2019文章评论与外链)、
Reddit 存档(pullpush)、Bitcointalk 直连、r.jina.ai 只读代理兜底。只读。"""
import os, re, json, html, urllib.parse, urllib.request, ssl, concurrent.futures as cf

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW=os.path.join(ROOT,'final-round','recon','raw'); os.makedirs(RAW,exist_ok=True)
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'}

def get(url, timeout=25, headers=None, save=None):
    h=dict(UA);
    if headers: h.update(headers)
    try:
        req=urllib.request.Request(url,headers=h)
        with urllib.request.urlopen(req,timeout=timeout,context=ctx) as r:
            b=r.read(); code=r.status
    except urllib.error.HTTPError as e:
        b=e.read(); code=e.code
    except Exception as e:
        return None,f'ERR {type(e).__name__}: {e}'
    txt=b.decode('utf-8','replace')
    if save: open(os.path.join(RAW,save),'w',encoding='utf-8').write(txt)
    return txt,code

def cdx(prefix):
    q=('http://web.archive.org/cdx/search/cdx?url='+urllib.parse.quote(prefix,safe='')+
       '&output=json&fl=timestamp,original,statuscode,mimetype&collapse=urlkey&limit=300')
    txt,code=get(q,30,save='cdx_'+re.sub(r'\W+','_',prefix)[:50]+'.json')
    rows=[]
    if txt and code==200:
        try:
            d=json.loads(txt)
            for r in d[1:]: rows.append(r)
        except Exception: pass
    return prefix,code,rows

def wayback_earliest(original_url, want_prefix='2019'):
    q=('http://archive.org/wayback/available?url='+urllib.parse.quote(original_url,safe='')+
       '&timestamp='+want_prefix+'0301')
    txt,code=get(q,25)
    snap=None
    if txt and code==200:
        try: snap=json.loads(txt).get('archived_snapshots',{}).get('closest',{}).get('url')
        except Exception: pass
    return original_url,snap

def extract_article(htmltxt, tag):
    if not htmltxt: return
    open(os.path.join(RAW,tag+'.html'),'w',encoding='utf-8').write(htmltxt)
    links=set(re.findall(r'https?://[^\s"\'<>\\)\\]+',htmltxt))
    keep=[]
    for u in links:
        u=u.rstrip('.,;')
        dom=urllib.parse.urlparse(u).netloc
        if any(k in dom for k in ('medium.com','google','gstatic','medium.news','facebook','doubleclick','schema.org','w3.org','cdn')): continue
        keep.append(u[:220])
    mails=set(re.findall(r'(?<![\w.-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',htmltxt))
    mails={m for m in mails if 'mhtml.blink' not in m and 'example.com' not in m and 'w3.org' not in m}
    handles=sorted(set(re.findall(r'medium\.com/@([A-Za-z0-9_.-]+)',htmltxt)))
    phones=sorted(set(re.findall(r'\+?\d{1,3}[-\s]\d{2,3}[-\s]\d{2,4}[-\s]\d{2,5}',htmltxt)))
    print(f'  [{tag}] 外链{len(keep)} 邮箱{sorted(mails)} 电话{phones[:6]}')
    print(f'  [{tag}] medium handles: {handles[:25]}')
    for u in sorted(set(keep))[:40]: print('   LINK',u)

def reddit_pullpush(q):
    url='https://api.pullpush.io/reddit/search/submission/?q='+urllib.parse.quote(q)+'&size=25'
    txt,code=get(url,25,save='pullpush_sub_'+re.sub(r'\W+','_',q)[:24]+'.json')
    out=[]
    if txt and code==200:
        try:
            for p in json.loads(txt).get('data',[]):
                out.append((p.get('subreddit'),p.get('title'),'https://reddit.com'+str(p.get('permalink'))))
        except Exception as e: return q,code,f'parse {e}: {txt[:100]}'
    return q,code,out or (txt[:120] if txt else 'no')

def simple(name,url,save,pattern=None):
    txt,code=get(url,25,save=save)
    print(f'\n--- {name} [{code}] {len(txt) if txt else 0}B ---')
    if not txt: print('  ',code); return
    if pattern:
        hits=re.findall(pattern,txt,re.I)
        print('  命中关键词次数:',len(hits))
    # 打印可见文本前若干
    t=re.sub(r'<script.*?</script>',' ',txt,flags=re.S|re.I)
    t=re.sub(r'<style.*?</style>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(re.sub(r'\s+',' ',t)).strip()
    print('  TEXT:',t[:600])

def main():
    print('===== Wayback CDX 作者/文章 =====')
    targets=['medium.com/@onesourgrape*','medium.com/@Trithemius*','medium.com/@sharonphilippe*',
             'medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254*']
    with cf.ThreadPoolExecutor(4) as ex:
        for pref,code,rows in ex.map(cdx,targets):
            print(f'\n{pref} [{code}] 快照{len(rows)}')
            for r in rows[:6]: print('   ',r[0],r[2],r[1][:110])
            if len(rows)>6: print('    ... 最早',rows[0][0],'最晚',rows[-1][0])
    print('\n===== 2019 文章最早快照 =====')
    art='https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254'
    o,snap=wayback_earliest(art)
    print('snapshot:',snap)
    if snap:
        raw_url=snap.replace('/web/','/web/2019id_/') if '/web/' in snap else snap
        txt,code=get(raw_url,35,save='article_wayback_2019.html')
        print('下载',code,len(txt) if txt else 0)
        if txt: extract_article(txt,'article_wayback_2019')
    print('\n===== Reddit 存档 pullpush =====')
    for q in ['OneSourGrape','"Securing Wealth in Poetry"','1K4ezpLybootYF23TM4a8Y4NyP7auysnRo']:
        qq,code,res=reddit_pullpush(q)
        print(f'--- {qq} [{code}]')
        if isinstance(res,list):
            for s,t,u in res[:10]: print('  r/'+str(s),'|',str(t)[:90],u)
            if not res: print('  0 条')
        else: print('  ',res)
    print('\n===== Bitcointalk 直连 =====')
    simple('bitcointalk-search','https://bitcointalk.org/index.php?action=search;search=OneSourGrape',
           'bct_search.html',r'OneSourGrape|Trithemius|cloudflare|captcha')
    print('\n===== r.jina.ai 只读代理兜底 =====')
    for nm,u,sv in [
        ('jina-reddit','https://r.jina.ai/https://www.reddit.com/search/?q=OneSourGrape','jina_reddit.txt'),
        ('jina-bct','https://r.jina.ai/https://bitcointalk.org/index.php?action=search;search=OneSourGrape','jina_bct.txt'),
        ('jina-medium','https://r.jina.ai/https://medium.com/@Trithemius','jina_medium.txt')]:
        txt,code=get(u,40,save=sv)
        print(f'--- {nm} [{code}] {len(txt) if txt else 0}B')
        if txt: print('   ',re.sub(r'\s+',' ',txt)[:500])
    print('\nDONE')

if __name__=='__main__': main()
