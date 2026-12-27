# 第 9 轮（2026-12-28）：Electrum 词表交叉验证 —— 那句"示例种子"是作者真钱包

> 本轮不是新扫描，是一次**取证复核**。目的是把第 7/8 轮撤回的结论重新钉实，
> 并补上一条此前谁都没查的线：文章里唯一明写的那句 12 词种子，到底属于哪个词表体系。

## 一、先说结论

文章正文里唯一明写的 12 词种子：

```
witch collapse practice feed shame open despair creek road again ice least
```

**它不是 BIP39，是 Electrum v1 老词表（1626 词）。**

- `witch` / `collapse` / `shame` / `least` 这 4 个词，**根本不在 BIP39 的 2048 词表里**；
- 但 12 个词 **全部**在 Electrum v1 老词表里；
- 全文 2559 词，**连续 12 词全部命中 Electrum 词表的窗口只有一个**，就是它。

也就是说：作者写的这句"示例种子"，不是随手编的英语句子，是**照着一个真实的 Electrum 钱包抄下来的**。

## 二、链上对上了

用 Electrum v1 的派生算法（seed 由老词表解码后做哈希拉伸，路径 `m/change/addr`，非压缩公钥）：

| 路径 | 地址 | 链上状态 |
|---|---|---|
| m/0/0 | `1DxkewpFoKadwJzyxyoiq3qu9v5r6M1ZAd` | 入账 31,129 sats，已花光，6 笔交易，最后一次 2019-03-11 |
| m/0/1 | `1LHpw7w7nMCGgCYEUDaYRhVkrrW2VmmmyA` | 入账 710,000 sats，已花光，2 笔交易 |

`m/0/0` 的最早一笔交易在 **2017-12-09**，一直用到 **2019-03-11**（也就是文章发表后一个月）。

这条线说明三件事：

1. **作者确实是个老玩家**：2017 年就在用 Electrum 老钱包，和简介 `Designer, Miner`、以及第 7 轮查出的"矿池归集"账目形态完全吻合。
2. **文章里的"示例"是有实物背书的**：他写的是自己钱包里的真种子（当然钱早花光了），不是糊弄人的假词。
3. **但它不是谜题答案**：这个种子派生的 6 个地址，全都不是 `1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`，链上也早已花空。作者说它是"Seed Phrase"示例，是实话。

## 三、和第 7 轮的关系

第 7 轮的核心结论是"位置基准是 1-based，之前的 GPS 穷举系统性错了一位"。本轮把配套的一件事钉死了：

- 作者**懂 Electrum 老钱包**（有 2017 年的真实使用记录），所以他写"BIP-39 seed phrases were implemented to create an english language backup"这句时，
  紧接着给的示例种子却是 Electrum 的 —— **他手上真的两套都有**。
- 这解释了为什么示例 1（电话法）按 1-based 取词会抽出 `faint lonely scale gate camera shoulder no board gold foreign for enough`，里面 `no` / `foreign` / `for` 三个都不是 BIP39 词 —— 示例本身就不是一个合法种子，只是演示"怎么取位"。

## 四、对下一步的意义

- **"明写种子就是答案"这条路已排除**（第 7 轮就排过，本轮补上词表层面的解释：它压根不是 BIP39 体系）。
- **作者的 BIP39 知识是真的**，所以谜题用的 12 词必然来自 BIP39 2048 词表，不会来自 Electrum / 其他词表 —— 这为所有"按 BIP39 剪枝"的扫描做了背书。
- 仍开放：非算术位置规则、24 词、passphrase。这些和第 8 轮的结论不变。

## 五、可复现

```bash
cd research
pip install coincurve bip_utils
python3 electrum_check.py
```

脚本会打印：逐词词表核对、全文唯一 12 词窗口、Electrum v1 派生地址、链上余额。

## 六、本轮其它动作

- 复核第 7 轮"文章被改过"的撤回：图注 `Yuanbao have been used since the Qin dynasty`、
  `Venezuelan Bolivar`、`Assortment of available hardware wallets`、`sympathetic stain`、
  `Fellows`、`safe migration of people`、`trithemian seed is a list` —— 在 2019-02-11 快照里
  **全部都在**（grep 计数均为 2，两文件都有）。之前 2386 vs 2577 的词数差是 `<figcaption>` 提取遗漏造成的假象。**正文实质未变，撤回成立。**
- 停掉了本轮误起的重复 GPS 扫描进程（第 8 轮已用 `gps_sweep_fixed_hi.py` 跑完 11,627 窗口、416 万短语、0 命中，无需重跑）。
