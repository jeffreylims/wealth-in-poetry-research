#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
作者公开痕迹定点核查（只读、零成本、不联系、不开盒）。
数据源：
  0) 本地 MHTML 全部外链 / mailto / 作者主页线索（离线，必成）
  1) GitHub 公开搜索：users / issues / commits / code（带 token，仅读）
  2) Reddit 公开搜索 JSON
  3) DuckDuckGo HTML / Bing 网页搜索（同 ID、标题、托管地址）
  4) Medium 账号页（OneSourGrape / Trithemius / SharonPhilippe）
原始响应落 final-round/recon/raw/，stdout 只打印标题+URL+短摘要。
"""
import os, re, json, time, html, urllib.parse, urllib.request, ssl, base64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'final-round', 'recon')
RAW = os.path.join(OUT, 'raw')
os.makedirs(RAW, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
      'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8'}
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
try: TOK = open(os.path.expanduser('~/.gh_tok')).read().strip()
except Exception: TOK=''

def fetch(url, headers=None, data=None, timeout=20, save=None):
    h=dict(UA)
    if headers: h.update(headers)
    req=urllib.request.Request(url, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            b=r.read(); code=r.status
    except urllib.error.HTTPError as e:
        b=e.read(); code=e.code
    except Exception as e:
        return None, f'ERR {type(e).__name__}: {e}'
    txt=b.decode('utf-8','replace')
    if save:
        open(os.path.join(RAW,save),'w',encoding='utf-8').write(txt)
    return txt, code

def strip_tags(s):
    s=re.sub(r'<script.*?</script>',' ',s,flags=re.S|re.I)
    s=re.sub(r'<style.*?</style>',' ',s,flags=re.S|re.I)
    s=re.sub(r'<[^>]+>',' ',s)
    return html.unescape(re.sub(r'\s+',' ',s)).strip()

def line(*a): print(' '.join(str(x) for x in a), flush=True)

# ---------- 0) MHTML 外链 ----------
line('\n========== [0] MHTML 外链 / 邮箱 / 作者线索 ==========')
mhtml=os.path.join(ROOT,'article.mhtml')
links=set(); mails=set(); medium_users=set()
if os.path.exists(mhtml):
    raw=open(mhtml,'rb').read().decode('utf-8','replace')
    for u in re.findall(r'https?://[^\s"\'<>\\)\\]+', raw):
        u=u.rstrip('.,;')
        if any(k in u for k in ('medium.com','google.com','gstatic','medium.news','facebook.com/tr','google-analytics','doubleclick','schema.org','w3.org')): continue
        links.add(u[:240])
    for m in re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', raw):
        if not any(x in m for x in ('example.com','w3.org','medium.com')): mails.add(m)
    for u in re.findall(r'medium\.com/@([A-Za-z0-9_.-]+)', raw): medium_users.add(u)
    for u in sorted(links):
        dom=urllib.parse.urlparse(u).netloc
        if any(k in dom for k in ('blockexplorer','blockchain','mempool','jesuslibraries','bit.ly','twitter','github','reddit','bitcointalk','youtube','facebook','instagram','linkedin','t.me')):
            line(' LINK',u)
    for m in sorted(mails): line(' MAIL',m)
    line(' MEDIUM-HANDLES', sorted(medium_users))
    json.dump(sorted(links), open(os.path.join(OUT,'mhtml_links.json'),'w'), indent=1)

# ---------- 1) GitHub ----------
def gh_search(kind, q, save):
    qs=urllib.parse.quote(q)
    url=f'https://api.github.com/search/{kind}?q={qs}&per_page=20'
    h={'Accept':'application/vnd.github+json'}
    if TOK: h['Authorization']='Bearer '+TOK
    txt,code=fetch(url,h,save=save)
    line(f'\n--- GitHub {kind}: {q} [{code}] ---')
    if not txt or code!=200:
        line('  ', (txt or '')[:200]); return
    try: d=json.loads(txt)
    except Exception: line('  bad json'); return
    for it in d.get('items',[])[:15]:
        if kind=='users':
            line('  USER',it.get('login'),it.get('html_url'),'|',(it.get('bio') or '')[:60])
        elif kind=='issues':
            line('  ISSUE',it.get('html_url'),'|',it.get('title','')[:90])
        elif kind=='commits':
            line('  COMMIT',it.get('html_url'),'|',(it.get('commit',{}).get('message','') or '').splitlines()[0][:80])
        elif kind=='code':
            line('  CODE',it.get('repository',{}).get('full_name'),it.get('path'),it.get('html_url'))

for q in ['OneSourGrape','onesourgrape','"Sharon Philippe" bitcoin','Trithemius coinmonks']:
    gh_search('users', q, 'gh_users_'+re.sub(r'\W+','_',q)[:30]+'.json')
gh_search('issues','OneSourGrape OR onesourgrape OR "Sharon & Philippe"','gh_issues_handle.json')
gh_search('commits','OneSourGrape','gh_commits.json')
gh_search('code','1K4ezpLybootYF23TM4a8Y4NyP7auysnRo','gh_code_addr.json')
time.sleep(2)

# ---------- 2) Reddit ----------
def reddit(q):
    qs=urllib.parse.quote(q)
    url=f'https://www.reddit.com/search.json?q={qs}&limit=25&sort=relevance'
    txt,code=fetch(url, headers={'User-Agent':'research-script/1.0 by unknown'}, save='reddit_'+re.sub(r'\W+','_',q)[:30]+'.json')
    line(f'\n--- Reddit: {q} [{code}] ---')
    if not txt or code!=200: line('  ',(txt or '')[:160]); return
    try:
        d=json.loads(txt)
        for ch in d.get('data',{}).get('children',[])[:12]:
            p=ch.get('data',{})
            line('  r/'+str(p.get('subreddit')), 'https://reddit.com'+str(p.get('permalink')), '|', str(p.get('title'))[:90])
    except Exception as e: line('  parse err',e, txt[:120])
for q in ['OneSourGrape','"Securing Wealth in Poetry" bitcoin','1K4ezpLybootYF23TM4a8Y4NyP7auysnRo','Trithemius coinmonks seed']:
    reddit(q); time.sleep(2)

# ---------- 3) Web 搜索 (DDG lite + Bing) ----------
def ddg(q):
    qs=urllib.parse.urlencode({'q':q})
    txt,code=fetch('https://lite.duckduckgo.com/lite/?'+qs, save='ddg_'+re.sub(r'\W+','_',q)[:30]+'.html')
    line(f'\n--- DDG: {q} [{code}] ---')
    if not txt: line('  err'); return
    # lite 结果链接
    found=0
    for m in re.finditer(r'<a[^>]+class="result-link"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', txt, re.S):
        u=html.unescape(m.group(1)); t=strip_tags(m.group(2))
        line('  ',t[:90],'->',u[:160]); found+=1
        if found>=10: break
    if found==0:
        links2=re.findall(r'href="(https?://[^"]+)"',txt)
        ext=[u for u in links2 if 'duckduckgo.com' not in u]
        for u in ext[:8]: line('  raw',html.unescape(u)[:160])
        if not ext: line('  no parse; bytes=',len(txt))

def bing(q):
    qs=urllib.parse.urlencode({'q':q,'count':20})
    txt,code=fetch('https://www.bing.com/search?'+qs, save='bing_'+re.sub(r'\W+','_',q)[:30]+'.html')
    line(f'\n--- Bing: {q} [{code}] ---')
    if not txt: line('  err'); return
    blocks=re.findall(r'<li class="b_algo".*?</li>', txt, re.S)
    for b in blocks[:10]:
        m=re.search(r'<h2>.*?<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', b, re.S)
        if m:
            u=m.group(1); t=strip_tags(m.group(2))
            sn=strip_tags(b)[:220]
            line('  ',t[:90],'->',u[:150])
            line('     ',sn[:200])
    if not blocks: line('  no b_algo; bytes=',len(txt))

for q in ['"OneSourGrape" bitcoin',
          '"Sharon & Philippe" Trithemius',
          '"Securing Wealth in Poetry" seed phone number',
          '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo']:
    bing(q); time.sleep(1)
for q in ['"OneSourGrape"','"Securing Wealth in Poetry" bitcoin puzzle']:
    ddg(q); time.sleep(1)

# ---------- 4) Medium 账号 ----------
for u in ['onesourgrape','trithemius','sharonphilippe','sharon-and-philippe']:
    txt,code=fetch(f'https://medium.com/@{u}', save=f'medium_{u}.html')
    line(f'\n--- Medium @{u} [{code}] {len(txt) if txt else 0}B ---')
    if txt and code==200:
        for m in set(re.findall(r'https?://(?:twitter|x|github|reddit|bitcointalk|linkedin|instagram)\.com/[A-Za-z0-9_./-]+', txt)):
            if 'medium.com' not in m: line('  SOCIAL',m[:160])
        bios=re.findall(r'"bio":"([^"]{0,200})"',txt)
        for b in list(dict.fromkeys(bios))[:3]: line('  BIO',b.encode().decode('unicode_escape','replace')[:160])
        titles=re.findall(r'"title":"([^"]{8,160})"',txt)
        for t in list(dict.fromkeys(titles))[:8]: line('  ART',t.encode().decode('unicode_escape','replace')[:140])

line('\n=== RECON DONE; raw in final-round/recon/raw ===')
