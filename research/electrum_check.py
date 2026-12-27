# -*- coding: utf-8 -*-
"""Electrum 老词表交叉验证：文章里那句"示例种子"到底是什么。

发现（2026-12-28）：
  文章正文唯一一句明写的 12 词种子
      witch collapse practice feed shame open despair creek road again ice least
  12 个词**全部**在 Electrum v1 老词表（1626 词）里，而其中 4 个词
  (witch / collapse / shame / least) 根本不在 BIP39 2048 词表里。
  并且这是全文唯一一个"连续 12 词全部命中 Electrum 词表"的窗口。

  用 Electrum v1 派生（seed = 老算法 PBKDF 拉伸，路径 m/change/addr）得到的地址
  在链上有 2017-12 到 2019-03 的真实交易记录 —— 说明这是作者本人早年用过的钱包，
  不是随手编的假词，但也不是谜题地址。

用法：python3 electrum_check.py
"""
import re
import sys

TARGET = '1K4ezpLybootYF23TM4a8Y4NyP7auysnRo'
SEED_STR = "witch collapse practice feed shame open despair creek road again ice least"

# ---------- 1. 词表交叉核对（不依赖第三方库） ----------
src = open('old_mnemonic.py', encoding='utf-8').read()
electrum = set(re.findall(r'"([a-z]+)"', src))
bip = set(w.strip() for w in open('english.txt', encoding='utf-8') if w.strip())

seed_words = SEED_STR.split()
print('Electrum v1 词表: %d 词 | BIP39 词表: %d 词' % (len(electrum), len(bip)))
print('\n示例种子逐词核对：')
for w in seed_words:
    print('  %-10s Electrum:%-4s BIP39:%-4s' % (
        w, '是' if w in electrum else '否', '是' if w in bip else '否'))
miss_bip = [w for w in seed_words if w not in bip]
print('\n不在 BIP39 的词（%d 个）: %s' % (len(miss_bip), miss_bip))

# 全文唯一连续 12 词全 Electrum 的窗口
art = open('article.txt', encoding='utf-8').read().split()
marks = [1 if w.lower() in electrum else 0 for w in art]
hits = [i for i in range(len(art) - 11) if all(marks[i:i + 12])]
print('\n文章 %d 词，连续 12 词全 Electrum 的窗口: %d 个' % (len(art), len(hits)))
for i in hits:
    print('  @%d: %s' % (i, ' '.join(art[i:i + 12])))

# ---------- 2. Electrum v1 派生 + 链上核查 ----------
try:
    from bip_utils import ElectrumV1Mnemonic, ElectrumV1SeedGenerator, ElectrumV1
except ImportError:
    print('\n[跳过派生] 未安装 bip_utils，先 pip install bip_utils')
    sys.exit(0)

mn = ElectrumV1Mnemonic.FromString(SEED_STR)
seed = ElectrumV1SeedGenerator(mn).Generate()
ev1 = ElectrumV1.FromSeed(seed)
print('\nElectrum v1 seed: %s' % seed.hex())
print('派生地址（m/change/addr，Electrum v1 用非压缩公钥）:')
found_target = False
for chg in (0, 1):
    for idx in range(3):
        addr = ev1.GetAddress(chg, idx)
        flag = ''
        if addr == TARGET:
            flag = '  <<< 命中目标地址'
            found_target = True
        print('  m/%d/%d -> %s%s' % (chg, idx, addr, flag))
print('\n是否等于谜题地址: %s' % ('是' if found_target else '否'))

# 链上核查（可选，联网时跑）
try:
    import json
    import urllib.request
    print('\n链上状态（blockstream.info）：')
    for chg, idx in [(0, 0), (0, 1)]:
        addr = ev1.GetAddress(chg, idx)
        url = 'https://blockstream.info/api/address/%s' % addr
        with urllib.request.urlopen(url, timeout=20) as r:
            d = json.load(r)
        cs = d['chain_stats']
        print('  %s  m/%d/%d  入账 %d sats / 已花 %d / tx %d' % (
            addr, chg, idx, cs['funded_txo_sum'], cs['spent_txo_sum'], cs['tx_count']))
except Exception as e:
    print('  （链上查询跳过：%s）' % e)
