# Round 2026-12-27: 福建—台湾海岸带坐标整片扫描 (negative)

## What was run (all foreground, real results)

1. **Place-list sweep**: 201 geocoded places (Fujian coast cities/counties, Taiwan, Shandong/Jiangsu/Zhejiang/Guangdong
   coast, Canada, world landmarks) × all decimal-precision combos that total 12 digits × ±3-unit jitter
   → 70,099 keys → 7 BIP39-checksum-valid candidates (1 of them the published Example-2 demo
   `388906770044` → `asset trial load ... honey`, confirming the pipeline), 6 false positives, 0 address match.
2. **Alignment fix**: `body.txt` is missing the 20-word article head
   (`Securing Wealth in Poetry / What if you could embed your net worth in a story / Photo by Barth Bailey / Revolution`).
   Prepending it and rescanning: 65,491 keys → 0.
   Hard negative: no window starting at `Revolution` or `My grandfather` can host a 12-word phrase
   (9th slot, offsets 80-89, has zero BIP39 words).
3. **Chinese-style 12-digit keys**: area code / postcode / longitude / 086 concatenations, 2,522 keys → 0.
   Block heights (562454, 570781), funding times (2019-02-10 14:47, 2019-04-08 17:37), unix stamps → 0.
4. **Regional grid sweep** (the decisive one): lat 22.0–27.2 N, lon 117.0–121.5 E at
   * lat 4 decimals + lon 3 decimals (Option A): 234,000,000 keys
   * lat 3 decimals + lon 4 decimals (Option B): 234,000,000 keys
   → 468,000,000 keys scanned with a bit-packed numpy filter (~0.9–2 M keys/s), 0 address match.
   (Candidate checksum-valid phrases are all listed in the run logs; none derived to the escrow.)

## Correction to an earlier claim

The "086 = China country code / 10 = Beijing area code / 116 = Beijing longitude" fingerprint is void:
Example 1's two phone numbers are just the 12 positions concatenated
(2,6,9,18,...,86,100,113,116 → `269182225457` | `086100113116`), so `086` is simply positions 86 and 100.
The Chinese hint rests only on the story content (ye-ye / yuanbao / Qingdao / Taiwan).

## Scripts

- `research/fastscan.py` — bit-packed BIP39 window filter (2 M keys/s single core)
- `research/grid2.py`, `research/g3.py` — regional coordinate grid sweep (multiprocessing)
- `research/fj3.py` — place-list + jitter sweep on the 20-word-padded text
- `research/geo2.py` — photon geocoding of the 201 places
