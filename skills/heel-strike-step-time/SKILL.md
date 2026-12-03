---
name: heel-strike-step-time
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates single-step time from two confirmed consecutive opposite-foot heel-strike
  timestamps, separately for self-selected and fastest comfortable walking. Use when a person has
  annotated walking-video events or gait-assessment event timestamps and wants a Chinese step-time
  record. Requires existing event measurements; does not process raw video or classify frailty.
---

# 足跟着地步时

按 Burch 等（medRxiv，2026）的正文定义，计算从一侧脚跟着地到下一次异侧脚跟着地的时间差。论文为预印本，未经同行评审。输入类型为个人视频标注或已有步态测量事件记录。

## 执行

```bash
python3 scripts/personal_report.py --measurements my_heel_strikes.csv --out out
```

可选 `--age`（岁）与 `--sex female|male|other|unknown` 只记录背景。年龄小于论文招募下限时提示适用范围，不改变计算。成功输出 `out/report.md` 和 `out/result.json`；缺项、错单位、无效数字或时间顺序错误时退出 3，写 `out/problems.json`，不保留旧的结果文件。

## 提供自己的着地记录

CSV 表头为 `item,value,unit`，时间单位写 `s` 或 `ms`。至少填写下列一整对；如果另一条件也填写了，则必须成对提供。

| item | 含义 |
|---|---|
| ss_heel_strike_s | 自选步行中一次脚跟着地的时间戳 |
| ss_next_opposite_heel_strike_s | 紧接着另一只脚脚跟着地的时间戳 |
| fast_heel_strike_s | 最快舒适步行中一次脚跟着地的时间戳 |
| fast_next_opposite_heel_strike_s | 紧接着另一只脚脚跟着地的时间戳 |

每对时间戳必须属于同一视频、同一计时起点，且两事件之间没有其他脚跟着地。起始脚可以是左脚或右脚，下一事件必须属于另一只脚；仅从两个数无法自动验证脚别和漏步，需要提供者确认。不能把同侧连续着地（跨步周期）、跨越转身或停顿的事件、不同试次、或未换成时间的帧号混用。不要根据视频文件名或帧率猜时间戳。

只处理已有事件记录；原始视频、姿态关键点 JSON/PDF 不能直接读入。不要要求用户下载论文、补充文档、研究人群数据或作者代码。若只有原始视频，说明此技能需要已确认的相邻异侧着地时间，不能声称完成了自动姿态估计。不要为了填入 FAST 数据让用户现场尝试快走。

输入时间戳允许 0–3600 秒，间隔须大于 0 且不超过 10 秒；这些是本工具的输入核查限制，不是论文阈值或生理参考范围。时间别名省略单位时不接受，带 `_s` 的规范键按秒读取；毫秒明确标注后精确乘 0.001。

## 解读范围

报告必须以论文卡片开篇，说明是所选单步而非整段平均值，并分别保留两种步行条件。不能以组均值、相关系数、Bland–Altman 一致性界限或回归直线为个人分档、校正系数或置信区间。不计算步长、步速、步速储备、衰弱评分和风险概率，不提供目标优化；这只是事件时间差测量。

原样保留：

> 边界: 这里只计算已确认的相邻异侧足跟着地事件之间的单步步时，不自动识别视频，不作衰弱诊断或风险预测，也不能据此开始、停止或调整药物。

正文和 PDF 已读到；Supplemental Document 1 被引用但没有取得下载链接，作者的数据仓库为空。两者均不用于当前的时间差计算。全文没有印出成对着地时间戳和相应步时的算例，测试仅检查输入与软件行为，不宣称复现原始视频流程。详见 `references/contract.md` 和 `references/claims.md`。
