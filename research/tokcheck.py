import re
h = open('article.html', encoding='utf-8', errors='ignore').read()
B = set(open('english.txt').read().lower().split())

def grab(start, end_marker):
    s = h.find(start); e = h.find(end_marker)
    seg = h[s:e]
    seg = re.sub(r'<[^>]+>', ' ', seg)
    seg = seg.replace('&#x27;', "'")
    return re.findall(r"[A-Za-z']+", seg)

raw = grab('The faint lines', '(2,6,9,18,22,25')
raw2 = grab('Such an asset', '(3,18,28,39,40,56,67,77')
t1 = [2,6,9,18,22,25,45,70,86,100,113,116]
t2 = [3,18,28,39,40,56,67,77,80,90,104,114]
print('raw', len(raw), 'raw2', len(raw2))
for name, W, t in [('ex1', raw, t1), ('ex2', raw2, t2)]:
    for filt, f in [('all', lambda w: True), ('len2', lambda w: len(w.replace("'", '')) >= 2)]:
        Wf = [w for w in W if f(w)]
        sel = [Wf[p-1].lower() for p in t]
        print(name, filt, sum(x in B for x in sel), sel)
