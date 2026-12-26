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

## 社区
- `floflo777/open-crypto-puzzles` — Wealth in Poetry 条目：
  <https://github.com/floflo777/open-crypto-puzzles/tree/main/2-mid-prizes/wealth-in-poetry-0-03btc>
  - PR #56（2026-11-04）：75,044 个位置向量 × 多派生族，0 命中
- `HomelessPhD/Wealth_in_Poetry` — issue #3 无新线索
- `Kolyn236/wealth-in-poetry_test` — 2026-08 的 PR，只做了线性 / GPS 扫描
- `agntn/puzzles` — 作者条目汇总
- privatekeys.pw / 社区状态：UNSOLVED

## 备注
- 作者 2020 年在评论区留过话（线索尚未拿到原文结论）。
- 作者 Medium 主页 2019 快照显示当时用户名为 OneSourGrape，主页只有这一篇文章。
- Steganographia 配图（`research/img/`）：1606 年法兰克福书名页，无数字表。
- 6 种分词文件都在 `research/`，`english_official.txt` 是官方 BIP39 英文词表。
