#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三轮：pullpush Reddit 存档。拉原帖与 reminder 帖全部评论、全局关键词、OP 历史发帖。只读公开数据。"""
import os, json, time, urllib.parse, urllib.request, ssl, datetime, re

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW=os.path.join(ROOT,'final-round','recon','raw'); os.makedirs(RAW,exist_ok=True)
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
BASE='https://api.pullpush.io/reddit/search'

def api(kind, **params):
    params.setdefault('size','100')
    url=f'{BASE}/{kind}/?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url, headers={'User-Agent':'research/1.0'})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req,timeout=30,context=ctx) as r:
                txt=r.read().decode('utf-8','replace')
            open(os.path.join(RAW,f'pp_{kind}_{re.sub(r"[^A-Za-z0-9]+","_",urllib.parse.urlencode(params))[:80]}.json'),'w').write(txt)
            return json.loads(txt).get('data',[])
        except Exception as e:
            if attempt==0: time.sleep(2); continue
            print('  APIERR',params,type(e).__name__,str(e)[:100]); return []

def ts(u):
    try: return datetime.datetime.utcfromtimestamp(int(u)).strftime('%Y-%m-%d')
    except Exception: return '?'

SUS=re.compile(r'(\+?\d{1,3}[-\s]\d{2,3}[-\s]\d{2,4}|38\.\d{3,}|77\.\d{3,}|1K4ezp|hint|phone|GPS|Qingdao|Taiwan|Canada|electrum|private key|seed)',re.I)

def show_post(p):
    print(f"\n### [{ts(p.get('created_utc'))}] r/{p.get('subreddit')} u/{p.get('author')} score={p.get('score')}")
    print('TITLE:',p.get('title'))
    st=(p.get('selftext') or '').strip()
    if st: print('BODY:',st[:1500])
    print('URL: https://reddit.com'+str(p.get('permalink') or ''))
    return p.get('author')

def show_comments(cs, op=None):
    cs=sorted(cs,key=lambda x:x.get('created_utc',0))
    print(f'  -- {len(cs)} 条评论 --')
    for c in cs:
        body=re.sub(r'\s+',' ',c.get('body','')).strip()
        if not body or body in ('[deleted]','[removed]'): continue
        mark='★OP' if c.get('author')==op else '   '
        flag=' ⚠KEY' if SUS.search(body) else ''
        print(f"  {mark} [{ts(c.get('created_utc'))}] u/{c.get('author')}{flag}: {body[:400]}")

def main():
    ops=set()
    print('========== 两个已知提交 ==========')
    for pid in ['aphdwv','lw5z8d']:
        ps=api('submission', ids=pid)
        if not ps:
            ps=api('submission', q='Securing Wealth in Poetry' if pid=='aphdwv' else 'bounty coinmonks 2019')
        for p in ps[:2]:
            a=show_post(p)
            if a and a!='[deleted]': ops.add(a)
            time.sleep(1.5)
            for lid in (pid, 't3_'+pid):
                cs=api('comment', link_id=lid)
                if cs: break
                time.sleep(1)
            show_comments(cs, a)
            time.sleep(1.5)

    print('\n========== 全局评论/提交关键词 ==========')
    for q in ['OneSourGrape','Trithemius coinmonks','1K4ezpLybootYF23TM4a8Y4NyP7auysnRo','wealth in poetry seed']:
        for kind in ('comment','submission'):
            rs=api(kind, q=q)
            print(f'\n--- {kind} q={q!r}: {len(rs)}')
            for x in rs[:10]:
                who=x.get('author'); ops.add(who) if who and who!='[deleted]' else None
                txt=(x.get('body') or x.get('title') or '')
                print(f"  [{ts(x.get('created_utc'))}] r/{x.get('subreddit')} u/{who}: {re.sub(r'\\s+',' ',txt)[:220]}")
            time.sleep(1.5)

    print('\n========== 可疑作者公开历史 ==========')
    for a in sorted(x for x in ops if x and x not in ('[deleted]','AutoModerator')):
        for kind in ('submission','comment'):
            rs=api(kind, author=a, size=100)
            if not rs: continue
            print(f'\n--- u/{a} {kind}s: {len(rs)} (最多100)')
            for x in sorted(rs,key=lambda y:y.get('created_utc',0)):
                txt=(x.get('title') or x.get('body') or '')
                print(f"  [{ts(x.get('created_utc'))}] r/{x.get('subreddit')}: {re.sub(r'\\s+',' ',txt)[:160]}")
            time.sleep(1.5)
    print('\nDONE')

if __name__=='__main__': main()
