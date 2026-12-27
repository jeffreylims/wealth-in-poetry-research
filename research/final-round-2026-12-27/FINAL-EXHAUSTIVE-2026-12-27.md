# 《Securing Wealth in Poetry》一次性收口报告

日期：2026-12-27
目标地址（托管/P2PKH）：`1K4ezpLybootYF23TM4a8Y4NyP7auysnRo`
目标公钥 hash160：`c6233aeb3a50a70b82fcd88d69b5f1a3ec6e355a`
链上：2 笔入账，合计 **3,124,630 sats**，7 年零花费（最近核验沿用 2026-08 社区快照与本地交易 JSON）。

本报告只记录**本次真实执行并留有日志/代码**的计算，以及可核验的外部台账；不把未运行的空间写成“已穷尽”，也不把受限枚举的负数表述成“答案不存在”。

---

## 1. 先校准裁判：两个官方示例与 Electrum 向量全部复现

任何“扫了多少地址”的前提是分词、位置公式、派生路径正确。以下三点零误差：

1. **示例 1（电话贪心）**：以 `Example` 为第 0 词，块 66 故事 124 词；位置
   `(2,6,9,18,22,25,45,70,86,100,113,116)`
   逐词得到
   `faint lonely scale gate camera shoulder adult game medal language a payment`。
   第 113 位确实是 `a`（非 BIP39 词），作者自承该例只演示取词、不追求合法种子。
   电话串 `269182225457086100113116` 的“最短且严格递增”贪心切分唯一等于上述 12 个数。

2. **示例 2（GPS 等距）**：块 69 共 121 词；`N=120` 时
   `index_i = d_i + round(i*N/12)` 等价作者原文“每读一位加十”的 `10i+d`。
   坐标 `38.8906 N / 77.0044 W` → 数字 `388906770044` →
   `(3,18,28,39,40,56,67,77,80,90,104,114)` →
   `asset trial load escape symbol story bomb picnic river aerobic mystery honey`，
   BIP39 校验和通过，并经 BIP44 `m/44'/0'/0'/0/0` 派生到公开测试地址
   `1NZnqz2yqbrsicgpV9nxHgDEfDPM1BcuNk`（与社区记录的诱饵地址逐字一致）。

3. **文中 Electrum 样例是真 old-Electrum 种子**：
   `witch collapse practice feed shame open despair creek road again ice least`
   经 Electrum 1626 词表 `mn_decode` 得到
   `25a39767960aafbdba67ad41f5657826`，与 floflo PR #56 公布值一致；
   它不是 BIP39（`witch` 等不在 BIP39 词表），也不是目标钥匙。

结论：词法（α 纯字母 / β 含数字两套）、锚点（块内 `Example=0`）、GPS/电话公式、BIP39 与 Electrum-v1 派生实现均被已知向量认证。目标不匹配是真实负数，不是派生库或口径错误。

---

## 2. 本次在本机真实跑完的有界空间

| 战役 | 空间 | 派生口径 | 结果 | 证据 |
|---|---|---|---|---|
| 祖父段 GPS 格内全枚举（α） | 566 词，447 个 120 窗，9,105 个 checksum 合法短语 | 三目的×双链×idx0–5，比公钥 hash160 | 0 | `cross_purpose.log` |
| 祖父段 GPS 格内全枚举（β 含数字） | 573 词，7,911 个合法短语 | 同上 | 0 | `cross_purpose.log` |
| 确定性数字钥匙库 | 536 把 GPS-12 钥匙 + 35 条电话长串；祖父/全文 × α/β；N=120 全滑窗与全长段首 | BIP44 ext/change idx0–11；Electrum-v1 压缩+未压缩 | 0 命中；全文 α 1 / β 2 个 checksum 短语均在教学示例高词密窗，派生非目标 | `hunt.log`、`hits.json=[]` |
| 华语/台湾语言编码补遗 | Unihan 两岸电报码 + Big5 十进制 + 拼音 T9；448 把 GPS-12、60 条长串；4 语料 | BIP44/49/84 hash160 + Electrum-v1 | 无一个短语通过 BIP39 checksum，0 命中 | `tw_code.log`、`tw_hits.json=[]` |

`cross_purpose.py` 实测：**17,016 个合法短语 × 3 目的（44/49/84）× 2 链 × 6 索引 = 约 61.3 万次公钥/hash160 比对，44 秒，退出码 0，命中 0。**

数字钥匙库覆盖（详见 `hunt.py`）：文章年份与数量串、两个示例号码与坐标、
链上两笔交易的金额/区块/时间戳/txid/地址数字、中文亲属与吉祥词的电报码与 GB 区位、
青岛/台湾/加拿大 18 个城市与地标坐标的多种经纬度格式与度分秒及反转。

> 说明：BIP49/84 正常编码是 `3...`/`bc1...`，不会等于 legacy `1...` 目标字符串；
> 本次仍统一比较**公钥 hash160**，以排除“同一公钥但地址版本/编码不同”的极端混用。

---

## 3. 社区已完成且可核验的更大规模战役（未合并 PR #56，2026-11-04）

`floflo777/open-crypto-puzzles` PR #56 提供了 `tools/oracle.py`（390 行，含 `--selftest`），
并用两套独立实现交叉。其台账（`analysis/tested.md`、`analysis/leads.md`）记录：

- 541 把数字钥匙、约 30 万次派生（压缩/未压缩）：0。
- 4 个干净示例种子的派生族（BIP44/49/84 多账户、裸 BIP32、主密钥、Electrum v1/v2）约 50 万地址：0。
- 示例种子的 passphrase/第 25 词（182 个文章词 + 文章词/短语暴力）约 7.8 万派生：0。
- 裸文本 hash/brainwallet 六种序列化、Electrum 2–4 标准种子、Electrum 1 旧种子：0；
  Electrum 实现与官方 `electrum.keystore` 对齐（本机未装 `electrum` 包，官方 keystore 交叉未在本机重跑；
  但 old 解码向量一致、派生代码逐行同构）。
- MHTML 33 个 MIME 部分、11 张原图 LSB、125 个 base58 样串 WIF 校验、双模型文风异常检测：无可疑通道。
- 21,465 个连续文章窗口中仅 5 个全为 old-Electrum 词表，派生均负。
- 题名页（Jesus College M.7.7，1606 法兰克福版）无密码表，唯一纪年 1606；
  耶稣学院图书馆博客提到的 1462/1516/1998 已纳入其钥匙枚举。

PR #56 的结论是：**文章内机械线索已关闭；剩余的是“作者特定数字”（真实电话号码、与情节绑定的真实地标）或未建模钱包族（24 词、BIP38、非标准 KDF/路径）。**

其他台账：`mpp112/NEGATIVE_RESULTS.md`（2530 空白分词、N/12 步长、868 地标、360 稳定元组、首 120 词 168,184 checksum 候选、BIP44 与 old-Electrum 均 0）；`HomelessPhD/Wealth_in_Poetry` issue #1–3；`mmarcel/coinmonk-puzzle`（标题/高亮词/数字提取与示例 113 替换，均负）。

---

## 4. “钥匙是否在公开范围”——作者本人的方法学声明（直接引用块号）

不是我们断言答案不在网上，而是作者写明了真实钥匙与公开教具的分离设计：

- **块 65（电话法）**：先写故事，再写 2–3 个电话号码，
  “These should be written **on a different page** to remove any connection between the text and the numbers.”
- **块 68（GPS 法）**：地标是“**chosen** that relates to a plot built around the given seed phrases”，
  坐标数字决定位置；通用演示值 `21.493021` 只产生 8 个示例位置，本身不是 12 位完整钥匙。
- **块 69 结尾**：“**Only you know which story contains your wealth.**”
- 公开的两个完整样例在密码学上是教具：示例 1 第 113 位是非词 `a`；
  示例 2 合法但派生到公开测试诱饵地址 `1NZnqz...`，不是托管目标。

因此，**公开 Medium 正文内出现的号码/坐标属于教学样例；作者定义的真实输入是“另一页的号码”和“作者选定的情节地标”，并可能对应作者未公开的另一段故事。** 这与“答案在公开范围”并不矛盾：若真实号码/地标/另一段文字曾出现在作者其他公开页面、存档、评论或链上行为中，仍属可取证的公开范围；但它们不在这篇文章的可见正文数字里。

### 已核到的作者公开痕迹

- 同一 Medium 用户 ID 的改名链：`OneSourGrape`/@onesourgrape（2019 发文）
  → 2020 `Sharon & Philippe`，简介 “Designer, Miner, Grape.”
  → 2023 存档已是 `Trithemius`，简介 “Designer, Miner”。
- MHTML 正文无作者个人站/Twitter/GitHub 外链（仅有被引用的 aantonop 等第三方链接）。
- GitHub `Trithemius` 为空号（2013 注册，2019-12 后无更新，无 name/bio/blog），无证据是本人。
- 2025-12 在 HomelessPhD issue #3 回复 “Good luck” 的是仓库维护者 HomelessPhD，**不是**谜题作者；此前“作者仍在 GitHub 回复”的归因作废。
- 两笔入账来源均为一次性/找零结构地址；第二笔 74,361 sats 在发文后 56 天（2019-04-08）才入账，无法作为作者 2 月写文时的设计常量。

---

## 5. 不可约的剩余空间（给规模与复跑方式，不谎报完成）

以下**没有**在本轮被“跑完”，原因是它们在缺少作者数字源时组合无界或派生极慢，且多数没有作者方法校准；如实列出：

1. **全文高词密窗的无数字格内枚举**：方法段/示例段 BIP39 词密度远高于祖父自然叙事，
   单窗 checksum 存活短语历史上可达约百万量级。本机三目的派生实测速率约
   **61.3 万地址/44 秒（约 1.4 万 hash160/秒，含每短语一次 PBKDF2）**；
   若某全文枚举产生 \(X\) 个合法短语，仅 idx0–5×三目的就约需
   \[
   t \approx \frac{36X}{1.4\times10^4}\ \text{秒}
   \]
   且未计 Electrum。\(X\) 为数千万时是数小时，数亿时是数十小时，超出单条命令时限，
   云主机会话也可能被回收。需要时应使用带断点续跑的脚本与持久日志，或在本地多核运行，
   不能用文字声称“已在后台跑完”。

2. **无数字源的 old-Electrum 全格枚举**：旧种子没有 BIP39 checksum 预筛，
   每个候选还要 100,000 轮 SHA-256 stretch（2 核约每秒数十候选量级），
   在全文尺度上不可行；社区仅对“连续 12 词全在旧词表”的 5 个窗口与已知定位候选做了派生。

3. **未建模钱包/种子形态**：15/18/24 词、BIP38 中间格式、非标准账户/索引/硬编码路径、
   其他脑钱包 KDF、未知第 25 词 passphrase。作者示例均为 12 词 BIP39/旧 Electrum，
   这些分支缺少文本依据，且各自空间开放。

4. **作者私有/故事外事实（信息量最高的非算力路径）**：
   - 祖父路线上的具体登船/靠岸点（青岛港/轮渡/火车站、基隆/高雄等）或加拿大实际落脚城市；
     目前只测了城市级与主要地标坐标，精确到建筑的 4–6 位小数坐标若不同，位置串会整体改变。
   - “另一页”的真实电话号码，或作者 2019 前后在 Bitcointalk/Reddit/Twitter/论坛的同 ID 痕迹。
   - 作者本人对“哪一段故事/哪个地标/哪两个号码”的确认（需明确批准才联系）。

---

## 6. 复跑

```bash
cd wealth-in-poetry
python3 final-round/cross_purpose.py     # 17016 祖父短语 × 三目的 hash160，约 44s
python3 final-round/tw_code.py           # 华语/Big5/T9 补遗，约 15s
python3 final-round/hunt.py              # 536 钥匙+35 电话串，约 23s
python3 final-round/intel/pr56_tools_oracle.py --selftest   # 需 pip install electrum 才能跑完整 Electrum 官方交叉
```

关键输入：`final-round/blocks.txt`（85 个 DOM 块）、`old_mnemonic.py`（Electrum 1626 词表）、
`unihan/`（Unihan 电报码）、`tx1.json`/`tx2.json`（两笔交易）。
社区原始材料存于 `final-round/intel/`（PR #56 的 `oracle.py`、README、leads、tested、puzzle.json）。

## 7. 一句话结论

凡是能从**这篇公开文章的文字、公式、已知数字、链上结构和华语编码**确定性推出的 12 词候选，
已用两套经示例认证的实现与社区约 90 万派生台账交叉完毕，目标 hash160 0 命中；
作者自己把真实号码放在“另一页”、把真实地标设为“自行选择”，因此继续突破需要一件
**文章外的一手事实**（真实号码/具体地标/作者其他公开痕迹），或明确投入长时无界枚举；
后者规模与速率已在上面给出，可脚本化、可断点、可自行复核。
