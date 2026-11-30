# make.fun 新闻图参赛作品（本地制作，未提交）

任务：Sum up 29 November's world news in one image
（https://make.fun/bounty/news-image-20261129 ，奖金 $100 分 50 名，
截止北京时间 2026-12-01 08:00）

## 作品

报纸头版风格，1024×1024 PNG。头版大标题点名日期
`SUNDAY, 29 NOVEMBER 2026`，头条为西班牙大选，另有 8 条网格新闻，
覆盖欧洲、中东、乌克兰、太空、非洲、移民与科技。

9 条新闻（均已按 2026-11-29 的公开报道核对措辞）：

| 位置 | 新闻 |
| --- | --- |
| 头条 | 西班牙大选：PP 132 + Vox 52 + UPN 2 = 右翼 186/350 席，Sánchez 认输，Feijóo 将任首相；投票率 78%，1982 年以来最高 |
| 网格 | 伊朗称 3 艘油轮在霍尔木兹海峡触雷（伊朗方面说法，未经独立证实；美方称已击毁一架布雷无人机） |
| 网格 | 泽连斯基提议前线停火 |
| 网格 | 神舟二十三号返回，搭载巴基斯坦首位航天员 Muhammad Zeeshan Ali（着陆为 UTC 11 月 29 日 21:21） |
| 网格 | 瑞士公投放宽武器出口限制 |
| 网格 | 以色列支持加沙稳定部队试点部署 |
| 网格 | 苏丹无人机袭击致 14 名平民死亡 |
| 网格 | 一日 2,027 名移民抵达克里特岛 |
| 网格 | OpenAI 反诉苹果，指控其非法施压供应商 |

措辞注意：霍尔木兹海峡油轮一事写的是“伊朗称”，因该说法未经独立证实，
且美方说法相反；神舟着陆按 UTC 算是 11 月 29 日，符合“在任何时区属于
11 月 29 日”的规则。

## 文件

- `main.py` —— 参赛程序（Python 3.13 标准库 only：`zlib`/`struct` 手写
  PNG 编码器 + 内嵌 5×7 点阵字体，程序自己画出整张图；无网络、无随机数、
  无时间戳）
- `entry.png` —— 生成的图片（即 `out1/entry.png` 的副本）
- `LICENSE` —— MIT 许可证
- `out1/entry.png`、`out2/entry.png` —— 两次独立运行的产物
- `VERIFICATION.txt` —— 验证结果
- `kit/` —— 官方工具包（解压后原样保留，仅供参考）

## 运行方法

```bash
MAKEFUN_OUTPUT_DIR=out python3 main.py
# 输出 out/entry.png，并打印文件大小与 sha256
```

要求 Python 3.13（本地验证用 Python 3.12.3 同样通过；程序只用标准库，
与 3.13 兼容）。不需要安装任何东西，不联网。

## 验证两次运行字节相同

```bash
MAKEFUN_OUTPUT_DIR=out1 python3 main.py
MAKEFUN_OUTPUT_DIR=out2 python3 main.py
sha256sum out1/entry.png out2/entry.png   # 两行哈希必须完全相同
```

验证结果见 `VERIFICATION.txt`：两次运行 sha256 完全相同，
文件 20,551 字节（上限 1,048,576），1024×1024 像素（上限 1024×1024），
PNG 各 chunk 的 CRC 全部通过，IDAT 解压后正好是 1024 行扫描线，
IEND 后无多余字节。

## 状态

仅本地制作与验证。**没有提交任何东西，没有创建密钥对或钱包，
没有推送到 GitHub，没有联系 make.fun。** 如要参赛，需由用户本人在
make.fun 账号下按工具包 RULES.txt 的流程提交（公开 GitHub 仓库 +
编码代理会话记录 + Solana 钱包签名等步骤均不在本次制作范围内）。
