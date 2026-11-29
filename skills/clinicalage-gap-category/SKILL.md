---
name: clinicalage-gap-category
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Classifies an existing ClinicalAge value or ClinicalAge gap using the six
  age-specific thresholds in Lian et al.'s longitudinal EHR study. Use when a person already has this
  model's result at age 40, 45, 50, 55, 60, or 65 and asks which of its four groups it falls into.
  Does not generate ClinicalAge from records or accept another clock as a substitute.
---

# ClinicalAge 差值分档

按 Lian 等《The Lancet Digital Health》（2026）正文四组定义和附表 23，
对已有的 ClinicalAge 年龄值或差值作离线分档。

```bash
python3 scripts/personal_report.py --measurements my_clinicalage.csv --age 40 --out out
```

输入 CSV/TSV 表头为 `marker,value,unit`。每次只提供一项：

- `clinicalage_years`：该论文模型的 ClinicalAge 年龄值。
- `clinicalage_gap_years`：该论文模型的 ClinicalAge 减去实际年龄。

两者单位均为岁（`a`、`years`、`岁`）；项目也接受 `ClinicalAge`、
`ClinicalAge gap`、`ClinicalAge差值` 等清单中的别名。
这不是常规血检项目，没有可确定的 LOINC 编码。

`--age` 是生成该次结果时的实际年龄，只能为 40、45、50、55、60、65。
不能用今天的年龄搭配过去的模型结果，也不能把 42 岁取整为 40 岁。
`--sex` 可选，接受 male/female/男/女/other/unknown，切点为男女合并值。

调用前确认数据来自本论文 ClinicalAge 原模型，且仅使用截至该年龄节点的病历。
不接受 PhenoAge、KDM、DNA 甲基化时钟或其他同名工具的年龄；
不能将这些年龄重命名为 ClinicalAge。没有原模型结果时，说明缺少的是该结果，
不要要求用户重新训练模型或购买化验来代替。

不要向用户索要论文 PDF、附表、队列数据、词表、模型权重或 GitHub 代码。
切点已经冻结在 `scripts/presets.py`；来源与核对范围见
[合同](references/contract.md)和[证据核对](references/claims.md)。

报告输出 `out/report.md` 与 `out/result.json`。输入缺失、单位不对、
范围不合理、同时提交两项或年龄不支持时，退出码为 3，
输出 `out/problems.json`，个人结果为空。

报告先展示论文卡片，再展示差值、组别、该年龄节点的三个切点。
分组是相对英国队列同龄分布的位置，不是四分位数、疾病诊断或治疗阈值。
等于切点归入较低编号组，负差值也可能落入第四组。
只复现印出的切点查表，不能复现原作者未公开的模型推理或未四舍五入分组。
该技能不提供目标情景：输入是既有模型结果，没有可独立调整的生活方式或化验变量。

每份报告必须保留以下原文：

> 边界: 本结果仅将已有的本论文 ClinicalAge 差值按英国 CPRD 队列的年龄节点切点分档，不从病历生成 ClinicalAge，不替代其他时钟，不预测个人疾病概率、寿命或干预效果；不能据此开始、停止或调整药物。
