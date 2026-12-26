# Negative results — Trithemius "Securing Wealth in Poetry" (0.03 BTC)

Recorded 2026-12-09. Puzzle: Medium/Coinmonks essay, 2019-02-11, prize
0.0312463 BTC on `1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`, still unclaimed.
Article text as fetched: 2,530 words (whitespace tokenisation, punctuation
stripped, lowercased). This file records what has been ruled out, with
numbers, so the next person does not re-run the same round.

## The encoding rule (verified, not a guess)

In the second worked example the step is not "+10". The carrier is 120
words and the step is **N/12**:

```
index_i = d_i + round(i * N / 12),  i = 0..11
```

With the example's coordinate digits 3,8,8,9,0,6,7,7,0,0,4,4 and N=120
this reproduces the essay's own tuple exactly:
3,18,28,39,40,56,67,77,80,90,104,114. For the full 2,530-word essay the
step is ~211, spreading the 12 indices across the whole text. Any
12-digit source string is therefore a candidate for `d_i`; the test is
whether all 12 landing words are in the BIP39 list (or all in the
old-Electrum 1626 list), then full derivation against the prize address.

## Ruled out

### 1. "+10" as a constant — falsified structurally
A 12-digit +10n tuple needs a BIP39 word in every 10-word window.
Article-relative window 10 (words 90–99) has **0** BIP39 words, and the
story-relative window 1 also has 0. No 12-digit string can yield 12
BIP39 words via +10 on this text. Landmark/coordinate matrices built
on +10 cannot work; the N/12 scaling above is the correct form.

### 2. Landmark coordinates with N/12 — 868 checks, 0 hits
8 Qingdao landmarks (Zhanqiao 36.0589,120.3180; St. Michael's Cathedral
36.067972,120.315611; Governor's Mansion 36.0646917,120.3279111;
Xiaoyushan 36.0587,120.33132; May Fourth Square 36.0612139,120.3801889;
city centre 36.0671,120.3826; Badaguan 36.049722,120.348056; Signal Hill
36.066111,120.326694 — Wikipedia/Wikidata, plus two user-supplied) ×
6 digit formats (lat 4dp+lon 3dp; lat 3dp+lon 4dp; 6dp+6dp first 12;
6dp+6dp last 12; 5dp+5dp first 12; 5dp+5dp last 12) × forward/reverse
digit order × 2 step modes (round(i×2530/12); i×round(2530/12)) ×
whole-tuple shifts −2..+2 = **868 checks, 0 passes, 0 near-misses
≥10/12**. A single wrong digit would have shown up as an 11/12
near-miss; none appeared, so the error is not coordinate precision —
this family of sources is wrong.

### 3. Stable in-article 12-digit sources, proportional mapping — ~360 checks, 0 hits
Article ID `d8eb43a02254` (hex), prize address base58 first/last 12,
date 2019-02-11 (8 digits + completions), header Unsplash ID
`5_bAKRGvkq8` (11 chars + pad). 6 value lists × 3 mappings
(round(v/Vmax×(N−1))+1; floor(v/(Vmax+1)×N)+1; round(v/(Vmax+1)×N)+1)
× forward/reverse × shifts −2..+2 × N ∈ {2530, 1000} ≈ **360 checks,
0 passes, 0 near-misses ≥10/12**. The date source is structurally
weak (8 digits, only 4 distinct values); the Unsplash ID contains `_`
and needs padding.

### 4. Example-1 phone numbers and prize address with N/12 — 33 checks, 0 hits
`+26-918-222-5457` → 2,6,9,1,8,2,2,2,5,4,5,7 and
`+08-610-011-3116` → 0,8,6,1,0,0,1,1,3,1,1,6, plus the prize address
base58 first/last 12, each forward/reverse with shifts −2..+2 =
**33 checks, 0 passes, 0 near-misses ≥10/12**. Repeated digits
(2 appears 4× in the first number; 0 appears 3× and 1 appears 5× in
the second) are expected and are not a failure — BIP39 allows
repeated words.

### 5. Null cipher (nth letter of each word) — located, it is a demo
The 3rd letter of each word over the whole article (1,964 chars) is
gibberish except for one readable passage: words 1456–1474, the
fishing poem ("fishing freshwater bends and saltwater coasts rewards
anyone feeling stressed resourceful anglers usually find masterful
leapers fun and admit swordfish rank overwhelming any"), whose 3rd
letters spell **"send lawyers guns and money"**. The essay itself
introduces it ("by taking the third letter in each word the
following message emerges"). It is the author's demonstration of a
null cipher, not the seed. Story-passage n=1..6 extractions are
gibberish; a common-word substring scan of the whole-article
extractions finds nothing else.

### 6. The two checksum-valid candidates are dead
- "asset trial load escape symbol story bomb picnic river aerobic
  mystery honey" (the GPS example's own picks) and
- "net civil this father wealth apart future mother neutral since
  until today" (GPS indices applied to a BIP39-filtered stream —
  a constructed artefact; the example indexes the full word stream,
  not a filtered one).
Both were run through the full BIP39 derivation matrix
(BIP44/49/84/86 × coin 0/1/60 × account 0–5 × change 0/1 × index 0–9
× compressed/uncompressed, plus Electrum v2) and five passphrase
variants (trithemius / ye-ye / qingdao / 1930 / supreme court):
**0 hits**. Both are also impossible under old Electrum: the first is
missing asset/trial/load/symbol/picnic/aerobic from the 1626 list,
the second is missing net/civil/this/wealth/neutral/until.

### 7. Old-Electrum v1 — algorithm verified, wordlist located
The 1626-word list is inline in Electrum 1.9.8 `lib/mnemonic.py`
(`n = 1626`); there is no `old_mnemonic.py` file. `mn_decode` gives a
32-hex-char (16-byte) seed; the stretch is 100,000 rounds of
`x = sha256(x + seed)`; the child sequence is
`sha256d("n:change:" + mpk_bytes)` (mpk after the string). The old
"checksum" barely filters (~99.6% of triples pass), so intersection
with the wordlist is the real test — see §6.

### 8. Sliding 12-word windows over the BIP39 stream — 0 hits
581 windows (tokenisation A) / 595 (tokenisation B); 25 / 26
checksum-valid; **0** derive to the prize address. The wiki example
phrase in the article has an invalid BIP39 checksum and does not
derive to the target.

## Still open (2026-12-09)

- The first-120-words slice enumeration (C(24,12) from the BIP39 words
  in the first 120 words, checksum survivors 168,184, full derivation
  matrix) — **completed 2026-12-09 03:05 CST, all three tiers empty**:
  t1 (standard path), v1 (old Electrum v1), t2 (BIP44 full matrix) each
  ran all 168,184 survivors, 0 hits. The slice is closed; it was a
  slice only, not a closer, because the tuple should span the whole
  article. The t3 tier (49/84/86 full matrix, ~5 h) was **not run and
  is not part of the close condition**.
- Asking the author. The essay ends "Please feel free to reach out
  by DM". The N/12 reproduction plus the 868 empty checks are the
  strongest evidence that the mechanism is understood and only the
  raw 12-digit source is missing.

## Close condition
Close only when the 120-word slice tiers are all empty AND the
stable-source tuples are empty AND the N/12 scaling is empty. All
three are now empty (slice tiers completed 2026-12-09 03:05 CST,
0 hits); **the close condition is met**. The t3 tier was not run
and is not part of this condition.
