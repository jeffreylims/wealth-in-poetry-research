# 参考资料

## 原文与快照
- Medium 原文（Trithemius, Coinmonks, 2019-02-11）：
  <https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254>
- 2019 原版快照（web.archive）：
  <https://web.archive.org/web/20190211203952/https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254>
- 快照比对结论：正文与现版一致，只有页面挂件差异（`research/snap2019.html` 是抓下来的一份）。

## 链上
- 目标地址：`1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`
- 浏览器：<https://mempool.space/address/1K4ezpLybootYF23TM4a8Y4NyP7auysnRo>
- 入账两笔：74,361 sats + 3,050,269 sats = 3,124,630 sats（约 0.0312463 BTC），**从未花出**
- 原始交易数据：`research/txs.json`

## 文中示例（已复核为演示，不是真钥匙）
- 例 1（电话号码法）位置元组：`2,6,9,18,22,25,45,70,86,100,113,116`
  - 拼串 `269182225457086100113116` → 贪心取递增数可精确复现该元组
  - 套回文章有 1 个槽位不是 BIP39 词（第 113 位是 `a`），社区也认为例 1 有瑕疵
- 例 2（GPS 法）位置向量：`3,8,8,9,0,6,7,7,0,0,4,4`
  - 极坐标/线性 `digit + 10*index`
  - 派生出的助记词 `asset trial … honey` 在任何常见路径下都不等于目标地址
- 例 1 私钥 `E9873D79C6D87DC0FB6A5778633389F4453213303DA61F20BD67FC233AA33262`
  对应的地址也不是目标地址

## 社区（2026-12-27 复查）
- `floflo777/open-crypto-puzzles` — Wealth in Poetry 条目：
  <https://github.com/floflo777/open-crypto-puzzles/tree/main/2-mid-prizes/wealth-in-poetry-0-03btc>
  - PR #56（2026-11-04，已合）：75,044 位置向量（21 分词 × ~880 数字源 × 多种切法）×
    BIP44/49/84、raw-hash brainwallet、Electrum m/0、Electrum old → **0 命中**；
    21,465 个连续 12 词窗里 0 个全 BIP39、5 个全 Electrum-old → 0；
    每条合法短语 × 67 个 passphrase 词 → 0。
  - 同 PR 两条事实订正：① 文中 `witch collapse … least` 是 Electrum 老格式种子
    （hex seed `25a39767960aafbdba67ad41f5657826`），不是 BIP39；
    ② Steganographia 那张配图只有 1606 年书名页，**没有密码表**（原 lead 1 关闭）。
  - 还剩的 lead：联系作者；模型外的钱包族（24 词、BIP38、自定义 KDF/路径）。
- `HomelessPhD/Wealth_in_Poetry` — issue #3（2026-12-09，mpp112 发）：
  N/12 规则用 N=120 精确复现示例 2 的元组（3,18,28,39,40,56,67,77,80,90,104,114）；
  868 个地标坐标 / ~360 稳定源元组 / 33 个电话地址 → 0 命中；
  原话：「规则明确了，只缺 12 位数字的来源」。
- `boomsatu/wealth-in-poetry-solver`（2026-11-19 更新）：Rust + 双 RTX 5090 CUDA 暴力，
  自称「精确 213.69 Billion」条候选，未见解出。
- `Kolyn236/wealth-in-poetry_test` — 2026-08 的 PR，只做了线性 / GPS 扫描
- `mmarcel/coinmonk-puzzle` — 2024-2025 的尝试（粗体词/高亮词/例1第113位替换等），全部无果
- `agntn/puzzles` — 作者档案页 + 条目页（2026）：
  <https://puzzles.agntn.dev/authors/trithemius> / <https://puzzles.agntn.dev/collections/wealth-in-poetry>
- privatekeys.pw / 社区状态：UNSOLVED（页面 2026-12 仍是 UNSOLVED）
- Reddit r/CryptoCurrency 2021-03 帖子（lw5z8d）35 条评论，全是猜/空钱包，无线索；
  有人留言说「好像已经有人破了」——链上没动，是传言。
- bitcointalk：没找到专门帖（floflo777 提到的条目没搜到公开帖）。

## 作者评论（2026-12-27 首次拿到原文）
- 见 `docs/AUTHOR-COMMENTS-2020.md`：两条 2019/2020 回复全文，
  讲「烧掉硬件钱包靠种子恢复」「记忆不可行，种子散在手写文本里、另页写 2–3 个电话号码」，
  **没有任何**关于 12 位数字来源 / 载体 / 派生路径的提示。
- 账号沿革：OneSourGrape → Sharon & Philippe（bio: Designer, Miner, Grape.）→ Trithemius（bio: Designer, Miner）。

## 备注
- 文中 `witch collapse … least` 那句：来源就是文中所链的
  <https://en.bitcoin.it/wiki/Seed_phrase> 2019 版页面上的示例
  （Wayback 2019 快照里就有），**不能**据此推断作者本人钱包是 Electrum old 格式。
  另：示例 1 的 12 个词也不在 Electrum old 词表里（只有 7/12 在）。
- Steganographia 配图（`research/img/`）：1606 年法兰克福书名页，无数字表。
- 链上复查 2026-12-27（mempool.space）：两笔入账 3,124,630 sats，`spent_txo_count: 0`，仍未花出。
- 6 种分词文件都在 `research/`，`english_official.txt` 是官方 BIP39 英文词表。
