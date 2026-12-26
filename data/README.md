# 大文件数据（压缩存档）

这里放的是中间候选池（通过 BIP39 校验和、但派生后 0 命中的文本）。原始体积合计约 1.2 GB，gzip 后约 68 MB，可直接解压。

| 文件（解压后） | 行数 | 原始大小 | sha256 |
|---|---|---|---|
| `all_s5.survivors.txt` | 3116330 | 214545283 | `505a7487cc412536e4d342f3373105e522cf96df5daba16c4c0862a801339e3b` |
| `article.txt.survivors.txt` | 450169 | 31959488 | `52376b01d56a4adf6d1e66284ce9d52be99a62afbd285794b0957d5324925d06` |
| `body.txt.survivors.txt` | 238262 | 16879161 | `b26c5d4e5f74f8e20e823219ae695e218a5918c781b5b417db787daed0918d87` |
| `both.survivors.txt` | 1054825 | 72598450 | `2770e96767460895a605066299f7c936af2d3625214c9adeace72937ab62bd7e` |
| `done.survivors.txt` | 1354275 | 93787092 | `4a81e45ccca1d1766c76b43ad747b6a1ed52e10a6a1beed52406f42f56c3065b` |
| `fulltext.txt.survivors.txt` | 818330 | 55324565 | `520eae34ad93c9503f80062d42f1461ab0467492ad56eb0042c167d29a5083b6` |
| `rss_clean.txt.survivors.txt` | 1152308 | 81472197 | `11123d7045d33b91e4e02fbba51e3576ce0422f5f2e3dd0c69c1a3b284519a86` |
| `text_hp.txt.survivors.txt` | 259306 | 18271707 | `f480df922bbd3e338a93a49ecd6fa4e91417c2498ca5e338a1d307aa04019543` |
| `todo.survivors.txt` | 1762055 | 120758191 | `b3475ac92a0ff5a7d7967f10a57c028071e644bab4cb36224524951b4b171170` |
| `tr.survivors.txt` | 1187543 | 83944252 | `546ac0c0f2dfaf43513b4a1b1202dc511e1a69594c9b06f94b90b34a314d28ea` |
| `tr_new.survivors.txt` | 1186455 | 83868329 | `9b850b4df87e02eb87092b95f6b6f66683efce96ba64f59332bb459b9fb094ff` |
| `wb.survivors.txt` | 299450 | 21188642 | `2c548da1d25ecd41311aaeb7ff7754b1dc433b1f67f98b51a8fc17cf9d707e75` |
| `words.txt.survivors.txt` | 135191 | 9515870 | `23d0e255602f8ec55c8b1ebe4a320fcf0bd60fadbcf8fc4a099bdd453677d643` |
| `article.txt.s5.txt` | 450169 | 31959488 | `52376b01d56a4adf6d1e66284ce9d52be99a62afbd285794b0957d5324925d06` |
| `body.txt.s5.txt` | 238262 | 16879161 | `b26c5d4e5f74f8e20e823219ae695e218a5918c781b5b417db787daed0918d87` |
| `fulltext.txt.s5.txt` | 948027 | 63958854 | `0b662cd2c089a3b3dcde0d685a86f3e7e1cb407161caf00b6e0b6c31f3c58013` |
| `rss_clean.txt.s5.txt` | 1152308 | 81472197 | `11123d7045d33b91e4e02fbba51e3576ce0422f5f2e3dd0c69c1a3b284519a86` |
| `text_hp.txt.s5.txt` | 813104 | 53461898 | `777b540d30f49f944d933d6b077109cb74ba14815b6c04e7a59b68634512ea6e` |
| `words.txt.s5.txt` | 135191 | 9515870 | `23d0e255602f8ec55c8b1ebe4a320fcf0bd60fadbcf8fc4a099bdd453677d643` |
| `todo_rest.txt` | 512055 | 34829913 | `87db205c109f29d29498458197181590f176a286f3cf51b055a3a7ab5c144481` |

解压：`gunzip -k data/<文件名>.gz`

重新生成：在 `research/` 下按对应脚本重跑即可（见 docs/DIRECTIONS.md）。
