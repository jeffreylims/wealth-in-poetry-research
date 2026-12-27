# Wealth in Poetry — 公开研究记录（未解出）

> 目标：破解 Trithemius（Coinmonks，2019-02-11）的比特币谜题 **Wealth in Poetry**。
> 状态：**未解出**。本仓库完整记录试过的每一个方向、每一轮扫描的规模、以及所有否定结果，
> 让后来的人不用把同样的路再走一遍。

- 文章：<https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254>
- 目标地址：`1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`（约 0.0312463 BTC，两笔入账从未花出）
- 谜题要求：按作者在文章中示范的方法，从正文里取 12 个词位 → BIP39 助记词 → 派生地址 = 目标地址

## ⚠️ 最新：位置基准 off-by-one 已发现（2026-12-28）

**七轮"数千万候选 0 命中"有了一个系统性解释**：仓库所有槽位扫描脚本用的是 **0-based 数组下标**，
而作者的"位置"是 **1-based 自然语言计数**。铁证：GPS 示例的位置元组按 1-based 取词得到
`asset trial load escape symbol story bomb picnic river aerobic mystery honey`，
**12 词全在 BIP39 词表内且校验和一次通过**；按 0-based 取词则含 7 个非 BIP39 词。

→ 受影响的扫描（`gps_sweep*.py`、`window10_scan.py` 的首槽、部分数字来源扫描）此前**整体左移了一个词**，
**"GPS 法分支已封闭"这个结论撤回**。

详见 [`docs/ROUND7-1based-fix.md`](docs/ROUND7-1based-fix.md)。

## 一句话结论

**六种分词 × 成百上千万候选位置向量 × 多种派生路径，全部 0 命中——但其中一部分是错在位置基准上（见上）。**
按修正后的 1-based 基准，GPS 法正在重扫（`research/gps_sweep_fixed.py`）。
剩下能走的路不在算力，而在"修正基准后的重扫 + 非算术规则 + 数字来源"。

## 这个谜题在考什么

作者在文章里给了两个"怎么做 12 个词位"的例子：

1. **电话号码法**：把两个电话号码拼成一串数字，从左往右**贪心取比上一个大的最小数**，
   正好切出 12 个数：`2,6,9,18,22,25,45,70,86,100,113,116`（即文中标注 ⇩ 的位置元组）。
2. **GPS 法**：坐标 → `digit + 10 * index` 之类的线性公式 → 位置向量
   `3,8,8,9,0,6,7,7,0,0,4,4`（按 0 起算）。

把这两个例子套回文章本身得到的 12 个词，**都不是**目标地址（也不是合法 BIP39 助记词：
GPS 例套全文有 2 个槽位没有合法 BIP39 词可选；例 2 的助记词 `asset trial … honey`
在 20+ 种派生路径下都不等于目标地址）。这说明文章自带的例子只是方法演示，
真正的那组 12 个词位 / 12 位数字串，作者没有公开。

## 我们的扫描框架

| 层 | 内容 |
|---|---|
| 分词（6 种） | `fulltext.txt` / `article.txt` / `text_hp.txt` / `body.txt` / `words.txt` / `rss_clean.txt` |
| 位置公式 | 等步长 `S*k+off`、`N/12` 逐位取整（floor/round/ceil ± 平移）、步长 10 全偏移、滑窗、贪心递增、累加、反向、句子/段落基址、哈希字节直映射… |
| 数字向量 | 槽位法枚举全部 `10^12` 个 12 位数字串（不依赖任何数字来源）；另加 200+ 种文中/链上/元数据数字来源 |
| BIP39 剪枝 | 词槽必须命中 BIP39 2048 词表 → 校验和验过 → 才进派生 |
| 派生矩阵 | BIP44（0/0, 0/1, 1/0；账户 0/1/2；压缩+非压缩）、BIP49、BIP84、BIP86、`m/0`、master、change 0/1、index 0/1、非压缩、旧 Electrum |
| 比对 | 派生出的地址直接与目标地址字符串比对 |

派生实现用官方 BIP39/BIP44 测试向量（`abandon ×11 + about` → `1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA`）
做过验收，**代码可信**。

## 各轮扫描规模与结果

| 轮次 | 方向 | 候选量 | 结果 |
|---|---|---|---|
| 前期 | 4 分词 × 等步长 S=1..511 × off∈{0,1} × 全部 10^12 数字槽位 | — | 0 |
| 前期 | 全文 step=10 全偏移 / 首 120 词 slice 的 C(24,12) 全组合 + 宽派生 / 各类候选数字源 | — | 0 |
| 12-26 | `N/12` 逐位取整公式（6 分词 × floor/round/ceil × 平移 −2..+2） | 9,834,680 → 校验和过 613,030 | 0 |
| 12-26 | 补 `article.txt` 全步长槽位扫 | 7,215,400 → 450,169 | 0 |
| 12-26 | 补 `fulltext.txt` 全步长槽位扫 | 15,158,880 → 948,027 | 0 |
| 12-27 | 宽派生（article+fulltext 合并去重 1,054,825；words+body 299,450；text_hp+rss_clean 1,762,055） | 3,116,330 条幸存者 × 多路径 | 0 |
| 12-27 | 滑窗扫描（6 分词 × 115–130 词窗 × 元组平移/翻转/缩放） | — | 只命中例 2 演示助记词 |
| 12-27 | 新数字来源（哈希指纹、base58 hash160、链上字段、图片尺寸、时间戳、日期、词频、段落词数…）+ 贪心/累加/反向规则 | 200+ 来源 | 0 |
| 12-27 | 新计数口径：Medium 官方 wordCount 2561 及 2547/2542/2530/2639/2717 当 N2（6 分词 × 3 取整 × 平移，槽位全扫） | 143 任务，约 1000 万+ | 0 |
| 12-27 | 句/段基址映射（元组当句号/段号/词号、二维坐标、12 句/段滑窗） | 45,959+ | 0 |
| 12-27 | 哈希字节直映射（sha256/sha1/md5/sha512/blake2 × ~35 个源串 × 3 种块切法） | 16,200 向量 | 0 |
| 12-27 | 全文 83 个数字的连续 12 窗口、故事里的生活数字、元组平均/乘积/几何平均 | — | 0 |
| 12-27 | null cipher（每词第 1–4 字母、逐词第 1–8 字母流） | 4 流 + 8 流 | 只有既知的 `send lawyers guns and money` |
| 12-27 | 页面元数据数字（97 responses / 11 min read / 日期 / post id 等 60 种排列） | 60 排列 × 4 公式 | 0 |
| 12-27（第 7 轮，未跑完） | 把字数基准 N 当自由参数整段扫（N=2350..2800，2390 个任务，规划 245,777,998 组合） | 已完成 463/2390 任务，0 命中 | 中断，可续跑 |

> 每一轮的原始日志在 `research/logs/`，每一轮的详细过程在 `docs/STATUS.md`，
> 逐条方向清单在 `docs/DIRECTIONS.md`。

## 已验证的死结论（别再走）

- **文章里的两个例子都是演示**：GPS 例套全文有 2/12 槽位无 BIP39 词可选；
  例 2 的 `asset trial … honey` 在 BIP44/49/84、账户 0/1/2、change 0/1、index 0/1、
  master、`m/0`、非压缩下全都不等于目标地址。
- **2019 原版快照（web.archive.org 20190211203952）正文与现版一致**，排除"文章被编辑过导致词流变化"。
- **Steganographia 配图**只是一张 1606 年法兰克福书名页，没有任何数字表；其余 5 张图也没有数字线索。
- **链上**：只有两笔入账（74,361 + 3,050,269 sats），从未花出，没有"已被解出"的迹象。
- **null cipher** 除了诗里那句已知消息，全是噪声。
- **线性公式（等步长 10 / N/12 取整）已覆盖全部 10^12 个数字向量** → 再找新的 12 位数字来源对这两条公式没有意义。
- **贪心递增规则空间约 6.5×10^29**（即使 BIP39 剪枝后 article 版仍有 2.2×10^22 种）→ 无法穷举，只能靠具体数字串。
- **代码仓库里两处拼写异常**（inconfiscatabilty / Norwrll / it's）对应的词位没拼出信息。

## 还没做的 / 下一步能接的

1. **第 7 轮续跑**：`research/nfull.py` 把 N=2350..2800 当自由参数整段扫，还差约 1900/2390 个任务。
2. **24 词（24 位数字）路径**：槽位乘积太大，只在候选数字源上做过点测（`newtry2.py`、`vec24.py`）。
3. **passphrase（第 25 个词）**：没有系统性扫描。
4. **示例 2 的分词口径**：标准词数 120 对应哪种分词尚未确认。
5. **非算术位置规则**的新假设，或依赖文章之外来源的数字线索（作者 2020 年评论区留言、社区仓库新进展）。
6. 社区现状：`floflo777/open-crypto-puzzles` PR #56（2026-11-04）已做 75,044 位置向量 × 多派生族（0 命中），
   2024 年后无新公开解法；`HomelessPhD/Wealth_in_Poetry` issue #3 无线索；`Kolyn236/wealth-in-poetry_test` 也只是线性/GPS 扫描。

## 仓库结构

```
wealth-in-poetry-research/
├── README.md
├── data/               # 全部中间候选池（*.survivors.txt / *.s5.txt），gzip 压缩，附 sha256 清单
├── docs/
│   ├── STATUS.md       # 完整进度日志（六轮，原样保留）
│   ├── tested.md       # 负面结果账本（含社区已做的扫描）
│   ├── DIRECTIONS.md   # 所有试过的方向逐条清单
│   ├── SOURCES.md      # 原文/社区/链上参考资料
│   ├── REVIEW-2026-12-27.md  # 全文复盘：电话法贪心规则复核 + GPS「2位经度」结构约束 + 金额8位数字疑点
│   └── conversation-log.md   # 整个研究过程的完整对话记录（已抹去个人凭据）
└── research/
    ├── *.py            # 35 个扫描脚本（见下表）
    ├── article.txt / body.txt / fulltext.txt / text_hp.txt / words.txt / rss*.txt   # 6 种分词
    ├── article.html / snap2019.html / reddit.json / txs.json / s1-s3.json
    ├── img/            # 文中 11 张配图
    ├── logs/           # 各轮扫描日志
    ├── community/      # 社区仓库快照（mpp112/Wealth_in_Poetry）
    ├── reference/      # 参考仓库快照（floflo777/open-crypto-puzzles）
    ├── checkpoints/    # 第 7 轮 nfull / n2scan 的进度标记（tar.gz）
    └── scratch/        # 研究中抓取/生成的临时数据（搜索快照、候选 JSON 等）
```

> 中间候选池（`*.survivors.txt`、`*.s5.txt`，原始合计约 1.2 GB）以 gzip 形式放在 `data/`，
> 压缩后约 68 MB，逐文件的行数 / 大小 / sha256 见 `data/README.md`。
> 它们是"通过 BIP39 校验和但派生后 0 命中"的产物，也可以按脚本在本地重跑生成。

### 脚本速查

| 脚本 | 做什么 |
|---|---|
| `btcderive.py` | 纯 Python secp256k1 + BIP32/BIP39 派生底座 |
| `scan_step.py` | 基础扫描工具：BIP39 词表、校验和、快速派生、目标地址 |
| `sweep_all_S.py` / `sweep_all_S2.py` | 等步长全槽位扫（枚举全部 10^12 数字向量） |
| `sweep_light.py` | 同上，跳过组合量过大的 S |
| `sweep_wide.py` / `wide_derive.py` | 阶段 1 落盘校验和幸存者 / 阶段 2 对其跑宽派生矩阵 |
| `emit_survivors.py` | 导出校验和幸存者 |
| `round_scan.py` | `N/12` 逐位取整公式扫描 |
| `window10_scan.py` | 步长 10 全偏移扫描 |
| `win_scan.py` | 滑窗扫描（115–130 词窗 × 元组变体） |
| `dslot.py` / `slot_test_str.py` | 给定 12 位数字串套槽位规则 |
| `cand_digits.py` / `cand2.py` / `datek.py` | 候选数字串生成与公式测试 |
| `newsrc.py` | 新数字来源（哈希/链上/元数据等）+ 新规则 |
| `hashpos.py` | 哈希字节直映射成 12 个位置 |
| `sentbase.py` | 句/段基址映射 |
| `nullc.py` | null cipher 字母流 |
| `n2scan.py` / `n2scan2.py` | Medium 官方词数等作 N2 的槽位全扫 |
| `nfull.py` | 第 7 轮：N=2350..2800 自由参数全扫 |
| `newtry2.py` / `vec24.py` | 24 词路径 / 元组派生向量 |
| `anchor_scan.py` | 锚点位置扫描 |
| `pairen.py` / `vec_test.py` / `tokcheck.py` / `recheck.py` / `derive_check.py` | 分词核对、候选复核、派生复核 |
| `scan2.py` / `scan3.py` / `scanrev.py` / `scan_step.py` | 早期版本扫描 / 反向位置扫描 |
| `old_mnemonic.py` | 旧 Electrum 助记词表 |

### 本地复现

```bash
cd research
pip install coincurve
python3 round_scan.py          # 例：N/12 逐位取整公式扫描（会重跑 9,834,680 组合）
python3 derive_check.py        # 例：给一条助记词，查常见路径是否等于目标地址
```

脚本默认读取同目录的 `article.txt` / `fulltext.txt` 等分词文件与 `english.txt` 词表
（`english_official.txt` 是官方 BIP39 英文词表副本）。

## 参考

- 原文：<https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254>
- 2019 原版快照：<https://web.archive.org/web/20190211203952/https://medium.com/coinmonks/securing-bitcoin-seed-phrases-in-stories-d8eb43a02254>
- 目标地址：<https://mempool.space/address/1K4ezpLybootYF23TM4a8Y4NyP7auysnRo>
- 社区仓库：`floflo777/open-crypto-puzzles`、`HomelessPhD/Wealth_in_Poetry`、`Kolyn236/wealth-in-poetry_test`、`agntn/puzzles`

## Abstract (EN)

Research log for the unsolved Bitcoin puzzle **Wealth in Poetry** (Trithemius, Coinmonks, 2019).
Goal: recover the 12-word BIP39 mnemonic whose derived address equals
`1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`. Across six tokenizations, full 10^12 digit-vector slot
enumerations for equal-step and N/12-rounding rules, wide derivation matrices (BIP44/49/84/86,
master, m/0, compressed/uncompressed), sliding windows, sentence/paragraph base mappings,
hash-byte mappings, 200+ candidate numeric sources and many non-arithmetic rules: **zero hits**.
Both published examples are confirmed demonstrations, not the key. The remaining space is
non-arithmetic rules and 24-word/passphrase paths — not more hashing power.
All scripts, logs and data are in this repository; the ~1.2 GB of intermediate candidate dumps
are included gzip-compressed under `data/` (about 68 MB, with sha256 manifest).
