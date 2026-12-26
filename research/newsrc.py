# -*- coding: utf-8 -*-
"""新数字/规则来源扫描：新来源 -> 新规则(greedy/cumulative/reverse) + 常规 polish 规则。"""
import re, hashlib, json, sys, os
import scan_step as SS
import btcderive as B

bip_list = SS.bip_list; bip_index = SS.bip_index; bip = SS.bip
TARGET = SS.TARGET
FILES = ('fulltext.txt','article.txt','body.txt','words.txt','text_hp.txt','rss_clean.txt')

def toks(fn):
    t = open(fn).read()
    return [w for w in (re.sub(r'^[^a-z]+|[^a-z]+$','',x.lower()) for x in t.split()) if w]

TOK = {fn: toks(fn) for fn in FILES}
for fn in FILES: print(fn, len(TOK[fn]))
print('bip', len(bip_list), bip_list[:3])

def b58decode(s):
    n = 0
    for c in s: n = n*58 + B.B58.index(c)
    b = n.to_bytes(25, 'big')
    return b

def digit_hash(txt, alg='sha256'):
    h = getattr(hashlib, alg)(txt.encode()).hexdigest()
    return h

SRC = {}
def add(name, s):
    s = re.sub(r'\D', '', s)
    if len(s) >= 12: SRC[name] = s

art = open('article.txt').read()
html = open('article.html', encoding='utf-8', errors='ignore').read()
addr = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
priv = 'E9873D79C6D87DC0FB6A5778633389F4453213303DA61F20BD67FC233AA33262'
hoe = 'witch collapse practice feed shame open despair creek road again ice least'

# A. 哈希/指纹类
for tag, txt in {
    'postid': 'd8eb43a02254', 'addr': addr, 'priv': priv, 'title': 'Securing Wealth in Poetry',
    'headline': 'Wealth in Poetry', 'author': 'Trithemius', 'author2': 'OneSourGrape',
    'article': art, 'artlen': str(len(art)), 'hoe': hoe,
    'four_q': 'How can we design for these fringe cases today to build individual freedom and agency for those living under unstable dictatorships, persecution, or war?',
    'nullmsg': 'Send Lawyers, Guns, and Money',
}.items():
    for alg in ('sha256', 'sha1', 'md5'):
        add(f'{tag}.{alg}', digit_hash(txt, alg))
    add(f'{tag}.len', str(len(txt)))

# B. 地址/私钥/哈希160
raw = b58decode(addr)
print('addr payload hex', raw[:21].hex(), 'chk', raw[21:].hex())
add('addr.b58val', ''.join(str(B.B58.index(c) % 10) for c in addr))
add('addr.b58valfull', ''.join(str(B.B58.index(c)) for c in addr))
add('addr.hash160hex', raw[:20].hex())
add('addr.hash160dec', str(int.from_bytes(raw[:20], 'big')))
add('addr.dec', str(int.from_bytes(raw[:21], 'big')))
add('priv.hex', priv.lower())
add('priv.dec', str(int(priv, 16)))
add('priv.hash160', B.hash160(bytes.fromhex('02' + '0'*64)).hex())
for t in json.load(open('txs.json')):
    add('txid.' + t['txid'][:8], t['txid'])
    st = t['status']; add('blockhash.' + t['txid'][:8], st['block_hash'])
    add('blockh.' + t['txid'][:8], str(st['block_height'])); add('blocktime.' + t['txid'][:8], str(st['block_time']))
    for vi in t['vin']:
        pa = vi.get('prevout', {}).get('scriptpubkey_address') or ''
        if pa: add('vinaddr.' + t['txid'][:8], ''.join(str(B.B58.index(c) % 10) for c in pa)); add('vinaddrfull.' + t['txid'][:8], str(int.from_bytes(b58decode(pa)[:21], 'big')))
    for vo in t['vout']:
        pa = vo.get('scriptpubkey_address') or ''
        if pa: add('voutaddr.' + t['txid'][:8], ''.join(str(B.B58.index(c) % 10) for c in pa))

# C. 助记词/示例 词长/索引
hoe_idx = [bip_index.get(w, -1) for w in hoe.split()]
print('hoe idx', hoe_idx)
add('hoe.idx', ''.join(str(i) for i in hoe_idx))
add('hoe.idxlast', ''.join(str(i % 10) for i in hoe_idx))
add('hoe.len', ''.join(str(len(w)) for w in hoe.split()))
add('ex1.pos', '269182225457086100113116')
add('ex1.pos2', '2 6 9 18 22 25 45 70 86 100 113 116')
add('ex2.pos', '3182839405667778090104114')
add('ex1.phone', '269182225457086100113116')
add('ex2.coord', '388906770044')
add('ex1.phone.diff', str([6-2,9-6,18-9,22-18,25-22,45-25,70-45,86-70,100-86,113-100,116-113]))

# D. 冰密码诗 / null cipher
poem = open('article.txt').read().split('Fishing freshwater bends')[1].split('--------------')[0]
poem = 'Fishing freshwater bends' + poem.split('--------------')[0]
pw = re.findall(r"[A-Za-z]+", poem)
print('poem words', len(pw), pw[:5], '3rd letters:', ''.join(w[2] if len(w)>2 else '' for w in pw))
add('poem.len', ''.join(str(len(w)) for w in pw))
add('poem.first', ''.join(w[0] for w in pw).translate(str.maketrans('abcdefghijklmnopqrstuvwxyz','01234567890123456789012345')))
msg = 'Send Lawyers Guns and Money'
add('msg.a1z26', ''.join(str(ord(c.lower())-96) for c in msg.replace(' ','')))
add('msg.len', ''.join(str(len(w)) for w in msg.split()))
add('msg.a1z26digits', ''.join(str((ord(c.lower())-96) % 10) for c in msg.replace(' ','')))

# E. 用户名/标签
for tag, txt in {'user': 'Trithemius', 'user2': 'OneSourGrape', 'pub': 'Revolution', 'pub2': 'coinmonks'}.items():
    add(tag + '.a1z26', ''.join(str(ord(c.lower())-96) for c in txt))
    add(tag + '.a1z26mod', ''.join(str((ord(c.lower())-96) % 10) for c in txt))
tags = re.findall(r'#([A-Za-z]+)', html)
print('tags', tags[:10])
add('tags.len', ''.join(str(len(t)) for t in tags))

# F. 时间戳/日期
add('ts.created', '1549899244'); add('ts.createdms', '1549899244668')
add('ts.modified', '1695057973'); add('ts.modifiedms', '1695057973036')
add('date.created', '20190211'); add('date.modified', '20230918')
add('date.pubtime', '20190211153404')

# G. 图片 尺寸/大小
dims = [('2592','1215'),('922','409'),('1400','561'),('865','485'),('4448','2555')]
add('img.dims1', ''.join(w+h for w,h in dims))
add('img.dims2', ''.join(w for w,h in dims)); add('img.dims3', ''.join(h for w,h in dims))
add('img.size', ''.join(str(os.path.getsize('img/'+f)) for f in sorted(os.listdir('img'))))
add('img.hw', ''.join(w+h for w,h in dims))

# H. 文章结构：段落/句子词数、词长序列
paras = [p for p in art.split('\n') if p.strip()]
add('para.wc', ''.join(str(len(p.split()) % 10) for p in paras))
add('para.wc2', ''.join(str(len(p.split())) for p in paras))
sents = [s for s in re.split(r'(?<=[.!?])\s+', art) if s.strip()]
add('sent.wc', ''.join(str(len(s.split()) % 10) for s in sents))
add('sent.wc2', ''.join(str(len(s.split())) for s in sents))

keytexts = {
 'title': 'Securing Wealth in Poetry',
 'subtitle': 'What if you could embed your net worth in a story?',
 'far': "If you've read this far, you've read every word required to access a wallet with .03 BTC. Good luck!",
 'beauty': 'The beauty of trithemian seeds is that they hide in plain sight.',
 'only': 'Only you know which story contains your wealth.',
 'connected': 'We are all connected by a few degrees from someone who has experienced or is experiencing a similar story.',
 'trith': 'A “trithemian seed” is a list of cryptocurrency backup seed phrases stored in an innocuous body of writing, such as a poem, story, or letter.',
}
for tag, txt in keytexts.items():
    wl = [len(re.sub(r'[^A-Za-z]','',w)) for w in txt.split()]
    wl = [x for x in wl if x>0]
    add(tag + '.wl', ''.join(str(min(x,9)) for x in wl))
    add(tag + '.wlfull', ''.join(str(x) for x in wl))
    add(tag + '.first', ''.join(w[0].lower() for w in txt.split() if w[:1].isalpha()).translate(str.maketrans('abcdefghijklmnopqrstuvwxyz','01234567890123456789012345')))

# I. 词频/重复词间距（"seed"等关键字出现位置的差）
low = [re.sub(r'^[^a-z]+|[^a-z]+$','',w.lower()) for w in art.split()]
low = [w for w in low if w]
for kw in ['seed','seeds','bitcoin','trithemian','gold','story','story','wallet','phrase','phrases','key','keys']:
    pos = [i for i,w in enumerate(low) if w == kw]
    if len(pos) >= 3:
        add('occ.'+kw, ''.join(str(p) for p in pos))
        add('dif.'+kw, ''.join(str(pos[i+1]-pos[i]) for i in range(len(pos)-1)))

# 数字标题/编号 "97"
add('claps', '97')
print('candidate streams:', len(SRC))
for k in list(SRC)[:20]: print(k, SRC[k][:40])

tested = 0; hit = []
def check_pos(fn, pos, label):
    global tested
    T = TOK[fn]; N = len(T)
    if len(pos) != 12: return
    if min(pos) < 0 or max(pos) >= N: return
    ws = [T[p] for p in pos]
    if any(w not in bip for w in ws): return
    idx = [bip_index[w] for w in ws]
    tested += 1
    if not SS.checksum_ok(idx): return
    a = SS.addrs_for(idx)[0]
    print('CHECKSUM-PASS', label, fn, pos, ' '.join(ws), 'addr', a, flush=True)
    if a == TARGET:
        print('*** HIT ***', label, fn, pos, ' '.join(ws)); hit.append((label,fn,pos))
        open('newsrc_hit.txt','a').write(repr((label, fn, pos, ' '.join(ws)))+'\n')


def greedy_nums(s):
    """例1规则：从左往右，每次取一个比上一个大最小的数。"""
    out=[]; prev=0; i=0
    while i < len(s) and len(out) < 12:
        best=None
        for L in range(1, min(4, len(s)-i)+1):
            v=int(s[i:i+L])
            if v>prev: best=(v,L); break
        if best is None: return None
        out.append(best[0]); prev=best[0]; i+=best[1]
    return out if len(out)==12 else None


def run_rules(label, s):
    # 1) greedy (例1)
    g = greedy_nums(s)
    if g:
        for fn in FILES:
            check_pos(fn, [x-1 for x in g], label+':greedy1')
            check_pos(fn, g, label+':greedy0')
            check_pos(fn, list(reversed(g)), label+':greedyrevo')
        for fn in FILES:
            N=len(TOK[fn]); check_pos(fn, [N-1-(x-1) for x in g], label+':greedyrev')
    # 2) cumulative walk
    d=[int(c) for c in s[:12]]
    pos=[]; cur=0
    for x in d: cur+=x; pos.append(cur)
    for fn in FILES:
        check_pos(fn, pos, label+':cum'); check_pos(fn, [p-1 for p in pos], label+':cum1')
        N=len(TOK[fn]); check_pos(fn, [N-1-p for p in pos], label+':cumrev')
    # cumulative with 0 start = digit
    pos2=[]; cur=d[0]; pos2.append(cur)
    for x in d[1:]: cur+=x; pos2.append(cur)
    for fn in FILES: check_pos(fn, pos2, label+':cumA')

    # 3) N/12 scaling, floor/round/ceil, shifts -2..2, base 0/1
    for fn in FILES:
        T=TOK[fn]; N=len(T)
        for base in (0,1):
            for sh in (-2,-1,0,1,2):
                p1=[round((k+base)*N/12)+d[k]+sh for k in range(12)]
                p2=[(k+base)*N//12+d[k]+sh for k in range(12)]
                p3=[-(-((k+base)*N)//12)+d[k]+sh for k in range(12)]
                check_pos(fn,p1,label+':n12r'); check_pos(fn,p2,label+':n12f'); check_pos(fn,p3,label+':n12c')
                # reverse from end
                check_pos(fn,[N-1-x for x in p1],label+':n12rrev')
        # 4) step10 all offsets (only offsets 0..? all)
        for off in range(0, N-10):
            p=[off+10*k+d[k] for k in range(12)]
            check_pos(fn,p,label+':step10')
        # reverse from end with step10
        for off in (0,1):
            p=[N-1-off-10*k-d[k] for k in range(12)]
            check_pos(fn,p,label+':step10rev')

print('running streams:', len(SRC))
for i,(k,s) in enumerate(SRC.items()):
    run_rules(k, s)
    if i % 50 == 0: print('...', i, 'tested', tested, flush=True)
print('DONE tested', tested, 'hits', hit)
