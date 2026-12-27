# 第七轮：位置基准 off-by-one 大发现（2026-12-28）

> 本轮核心：**发现仓库全部槽位扫描脚本用错了位置基准（0-based 而非 1-based）**。
> 这是六轮"数千万候选、0 命中"的一个系统性解释——不是谜题不可解，是我们一直在错一个词。

---

## 一、发现过程

用文章自带的 GPS 示例反推位置基准，两个口径各套一遍，看哪个能凑出**合法 BIP39 助记词**。

示例 2 原文（119 词）：

```
Such an asset to be represented by an experienced and mature lawyer particularly when you
have a trial in front of the Supreme Court of the USA. ... ordering ginger tea with honey ...
```

作者标注位置元组 `(3,18,28,39,40,56,67,77,80,90,104,114)`。

### 口径 A：0-based（把"位置 3"当成数组下标 3，即第 4 个词）

```
to, in, your, Symbol, of, Our, himself., by, when, exercises., during, to
```

→ 其中 `to / in / your / of / by / when / during` 全不是 BIP39 词 → **不是助记词**。

### 口径 B：1-based（把"位置 3"当成第 3 个词）

```
asset, trial, load, escape, symbol, story, bomb, picnic, river, aerobic, mystery, honey
```

→ **12 个词全部在 BIP39 2048 词表内，且校验和一次通过。**

```
asset trial load escape symbol story bomb picnic river aerobic mystery honey
```

**BIP39 校验和通过不是巧合**：随机 12 个词通过校验和的概率是 1/16，而这里 12 个词全部命中词表
（若随机，期望只有约 12×(2048/约20000)≈1.2 个词能命中）。两件事同时成立，只能说明
**作者的"位置"是 1-based 自然语言计数（第 1 词、第 2 词……），不是程序下标。**

### 交叉验证：示例 1（电话法）

位置元组 `(2,6,9,18,22,25,45,70,86,100,113,116)`。

- 1-based 取词：`faint lonely scale gate camera shoulder no board gold foreign for enough`
- 其中 `no / foreign / for` 不是 BIP39 词 → 不是助记词（示例 1 本来就是演示/诱饵，符合预期）
- 0-based 取词：`lines expanse hard I over and adult game medal language a payment`
- 其中 `I / a / and / over` 也不是 BIP39 词

两个口径都不成立 → 示例 1 确认为纯演示，但**它的位置元组和示例 2 用的是同一套 1-based 计数**
（作者手写"第 3 个词"时不会去想数组下标）。

---

## 二、这意味着什么：仓库此前扫描存在系统性 +1 偏移

`gps_sweep.py` 的核心循环：

```python
for d in range(10):
    if T[10 * i + d] in BIPIDX:      # ← 错：这是 0-based
        c.append((d, BIPIDX[T[10 * i + d]]))
```

作者规则的 1-based 等价写法应为：

```python
idx = 10 * i + d - 1                  # ← 1-based 位置 10i+d 对应下标 10i+d-1
if idx >= 0 and T[idx] in BIPIDX:
```

**每一个槽位都整体左移了一个词**，于是：

- 11,627 个唯一 120 词窗口里，**真正的答案所在的那个组合从未被枚举到**；
- 第一遍（BIP44 0/0，1,319,300 条短语）与第二遍（8 条路径，共约 570 万条短语）全部 0 命中，
  完全可以用这个偏移解释。

### 受影响范围（诚实清单）

| 脚本 | 是否受 +1 偏移影响 | 说明 |
|---|---|---|
| `gps_sweep.py` / `gps_sweep2.py` / `gps_orig.py` | **受影响** | 槽位内 `T[10i+d]`，整体左移一词 |
| `window10_scan.py` | **部分** | 它枚举 off=0..N，其中 off=9 那一路等价于 1-based 结构但窗口起点后移一个槽，**首槽 (0–9) 永不覆盖** |
| `scan_step.py`（等步长） | 不受 | `off ∈ {0,1}` 两路都跑，覆盖两种对齐 |
| `round_scan.py`（N/12） | 不受 | 逐位取整 + 平移 −2..+2，覆盖了 ±1 |
| `nfull.py` / `n2scan*.py` | 不受 | 同上，平移覆盖 |
| `sweep_all_S*.py` | 不受 | `off ∈ {0,1}` |
| 各类数字来源扫描（`newsrc.py` 等） | **受影响** | 若把数字展开成 `10i+d` 型位置，同样偏一词 |

结论：**"GPS 法全分支已封闭"这个原有结论要撤回**，它是建立在错误基准上的。

---

## 三、本轮新产物

| 文件 | 作用 | 状态 |
|---|---|---|
| `research/gps_sweep_fixed.py` | GPS 法**正确 1-based** 全量重扫（11,627 窗口 × BIP44 0/0） | 运行中，断点目录 `gpsdone_fixed/` |
| `research/logs/gps_sweep_fixed.log` | 上述日志 | 实时 |

### 正确基准下的初步结果（截至本文件写入）

- 已扫窗口：4,215 / 11,627
- 通过 BIP39 校验和的短语：1,949,611 条
- 命中：**0**

（扫描继续中，最终结果另行追加到本文件末尾。）

---

## 四、顺带核实的两件事

1. **文章正文从未被实质修改**。上一轮怀疑的 7 处"新增图注/句子"（Yuanbao 铜钱、委内瑞拉玻利瓦尔、
   2018 硬件钱包合照、Washington 隐形墨水、Fellows' Library M.7.7、`safe migration of people`、
   `trithemian seed is a list`）在 **2019-02-11 的快照里 grep 计数全部为 2**（两个文件都有）。
   此前的"2386 词 → 2577 词、文章被改过"是提取函数只抓 `<p>` 漏掉 `<figcaption>` 造成的误判，**已撤回**。
2. **文章里从头到尾没有 `0.03124630` 这串数字**。现版与 2019 快照都只写 `.03 BTC`；
   `0.03124630` 是链上两笔入账（3,050,269 + 74,361 sats）之和，是余额不是作者写的字。
   → **"金额 8 位数字是钥匙前段"这个假设彻底作废**（此前 `amt8.py` 已用穷举证明 8 位不可能同时落在 8 个 BIP39 词上，
   现在连"作者写过这个数"的前提也没了）。

---

## 五、链上取证补充（本轮新增）

谜题地址 `1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`：2 笔入账、0 花出、3,124,630 sats 静置七年。

作者侧资金流向已经画出：

```
2019-02-10 入账 3,050,269 sats → 谜题地址
   └ 同一钱包找零 37zCuq9LFn...（259,414 sats）
        └ 94 分钟后并入 55 输入的归集交易 750bfa31...
             → 3PrnUo7J54WG13Wve2PvdTsNJovoAd5uU1（12,775,066 sats）
                  ├→ 18wt6tXx29DKKnGH4g7JPVGLGUL7orTvmi（9,591,996 sats）
                  │     ├→ 37SzQcmcXC8JYposRF9zQ3UFz8J1RQsuMR（23,500,000 sats，18 输入）
                  │     │     → 3CXnSEkTyNseTANULqPKtPLAEF7S2awQaR（117,075,135 sats）
                  │     └→ 1MgM53WHLwE2AKq6kKjop6L2sayGwcwk8E（261,881 sats，找零）
                  └→ 3FRjSHpi278Gsp3LqVYucGJnnBErzyyY1h（3,180,591 sats）
                        → 32TX1UprESqcWM7mTd4rFuHoPUHUPZkNTD（2,116,771 sats）
                             → 1evrhVexQ5bLJVdWmXUDkvNLZNYXdLNeW（1,053,203 sats）
                             → 3JfjFZahNExYMfwY4UE5G2P3rzePteHE98（1,061,071 sats）
```

55 输入、全 `3` 开头 P2SH、按金额升序 → **矿池支付归集**的典型形态，与作者简介 `Designer, Miner` 吻合。
也就是说：他当年是拿矿池收入的一小部分（约 0.03 BTC / 百来美元）设的这个局，
其余资金正常在交易所/托管流转，**只有谜题地址七年一动不动**。

**判断**：这是一个认真设局、设完就不碰的真谜题，不是假谜题、也不是"钱早就没了"。
与"2019 年那点钱不值一提、没必要撒谎"的判断一致。

---

## 六、下一步（本文件写入时的计划）

1. `gps_sweep_fixed.py` 跑完 11,627 窗口（BIP44 0/0）。若 0 命中，追加 8 条派生路径重扫。
2. 用 1-based 正确基准**重跑** `window10_scan.py` 的覆盖盲区（首槽 0–9），这是 heat 区。
3. 用 1-based 正确基准重跑受影响的数字来源扫描（`newsrc.py` 一族）。
4. 若仍未中：考虑 24 词路径与 passphrase（第 25 词）。

已确认无效的方向（勿再走）：金额 8 位数字、文章被改、中文拼音/笔画/谐音锚点、null cipher 变体。
