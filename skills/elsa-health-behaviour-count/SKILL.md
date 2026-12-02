---
name: elsa-health-behaviour-count
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the ELSA three-item health behaviour count from current smoking, weekly
  drinking days and self-reported physical inactivity. Use when a person asks to score these
  behaviours or compare questionnaire targets using this method. Reports component scores and the
  total in Chinese without estimating individual dementia probability or intervention benefit.
---

# ELSA 三项健康行为计数

采用 Taylor 等 medRxiv（2026）预印本 v1 的 Methods/Mediators 定义。
数据类型为个人问卷；研究对象为英国ELSA中老年人。这个计数记录三项行为，
不是临床风险量表，也不需要询问儿童虐待经历。

## 执行

```bash
python3 scripts/personal_report.py --measurements my_behaviours.csv --out out
```

CSV 表头为 `marker,value,unit`，三项都必须有答案。单位 `1` 表示指示值或计数。

| marker | 询问与填写规则 |
|---|---|
| current_smoker_indicator | 目前是否吸烟？1=是，0=否（包括已戒烟）。不填包年或每日支数。 |
| alcohol_days_per_week | 通常每周有几天饮酒？填0–7整数天数，不填杯数或酒精克数。至少5天计入。 |
| inactive_indicator | 是否从不或很少做中等或剧烈运动？两类运动均符合时填1，否则填0；无法判断先补问。 |

每项符合定义计1分，三项相加。运动保留原文“never or rarely”类别；不要将它
擅自改成每周分钟数、步数或运动指南达标判定，也不要因很少做剧烈运动而忽略
经常做中等运动的回答。中文是说明性翻译，未经过此研究的中文问卷验证。
未知不是0。只知道饮酒“经常”、总分或笼统说“不爱运动”时不能代填。
这是当前问卷读数；论文历史数据来自ELSA多个波次，不能混称为原队列复测。

可选 `--age`、`--sex` 仅作背景，不改变得分，无须为计数补问。
可选 `--targets targets.csv` 使用同样表头，允许只给需要比较的项目。
生成 `out/report.md`、`out/result.json`、`out/levers.json`。
敏感度列举各项合法离散取值下的计数变化，不提供连续导数。
目标情景不是因果干预预测；不要把减少饮酒天数同时增加单次酒量当作改善。
任何当前输入或目标错误、缺少必需答案均退出3，并写 `out/problems.json`；
错误报告不保留旧的结果或目标比较文件。

## 报告规则

报告以论文卡片开头，保留预印本状态，列出三个项目与总分，不划分风险档。
0分不能解释为安全、没有痴呆或不需要评估。不要乘用队列HR，不输出个人
痴呆概率、寿命、心理健康诊断或风险降低百分比。目标情景只表示计数变化。

原样保留：

> 边界: 这是研究定义的行为计数，不是个人痴呆概率、诊断或干预收益；低分不代表无风险，分数变化不能解释为痴呆风险变化；不能据此开始、停止或调整药物。

不要要求用户提供全文、补充表、ELSA队列文件、GitHub代码或儿童虐待细节。
运行不访问网络，所需定义已固定于 `scripts/presets.py`。
不提供药物或补剂剂量，不给启停药指示。
来源与可复现性差距见 `references/contract.md` 和 `references/claims.md`。
