---
name: mcsa-ptau217-risk-lookup
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Matches a cognitively unimpaired adult's plasma p-tau217, baseline age, sex, and
  APOE ε4 carrier status to the MCSA study's printed 5- and 10-year MCI and dementia risk table. Use
  for p-tau217 cognitive-risk questions only when the Fujirebio Lumipulse RUO version 2 assay is
  confirmed and age is exactly 65, 75, or 85 with p-tau217 exactly 0.072, 0.124, or 0.324 pg/mL.
  Preserves printed confidence intervals and less-than bounds; rejects unprinted combinations.
---

# MCSA血浆p-tau217认知进展风险查表

使用 Algeciras-Schimnich 等发表于 JAMA Neurology（2026）的 Supplement 1、eTable 7。
这是36组已印出组合的严格查表版，未实现连续风险方程。

## 一条命令

```bash
python3 skills/mcsa-ptau217-risk-lookup/scripts/personal_report.py --measurements skills/mcsa-ptau217-risk-lookup/examples/measurements.csv --age 75 --sex female --out out
```

示例CSV只是论文示例，不是用户的测量；实际运行时替换为本人的数据路径。

## 需要的输入

CSV表头为 `item,value,unit`，通过 `skill.json` 中英文别名及单位换算读取。

| 输入 | 填法与适用条件 |
|---|---|
| `ptau217_pg_ml` | 血浆p-tau217，单位pg/mL；也接受ng/L（乘1）或ng/mL（乘1000）。严格匹配0.072、0.124、0.324。 |
| `apoe_e4_carrier` | 0=不携带；1=携带至少一个ε4。未知不能填0，不能直接填等位基因个数2。 |
| `cognitively_unimpaired` | 采血时经临床评估确认认知未受损填1；不是“没有主诉”的同义词。 |
| `lumipulse_ruo_v2` | 确认Fujirebio Lumipulse G1200、G p-tau217 plasma RUO version 2后填1。未知或其他平台不适用。 |
| `--age` | 采血时年龄，仅65、75、85岁；不能取整或就近替代。 |
| `--sex` | 论文性别分组female或male。 |

前三个浓度是原队列的示例分位点，不是诊断切点或低中高分档。单位可精确换算，检测平台不能换算。
当前已有MCI或痴呆者不使用本表；不能为取得结果而修改适用性确认项。

输入缺失、单位错误、越界、平台不符或组合未印出时，退出3并写 `out/problems.json`。
让用户补充本人报告中缺失的信息，不能猜测遗传状态、认知状态或检测版本。

## 报告与情景

生成中文 `out/report.md`（论文卡片在个人结果之前）、`out/result.json` 和 `out/levers.json`。
四项结局各输出风险与95%置信区间两端，单位均为百分数；`<0.5`保留为字符串，不能当成零或0.5计算。
它们是考虑死亡竞争风险的累计发生概率，不是当时仍处于MCI状态的占比；MCI和痴呆概率不能相加。

若用户要求比较其他浓度，可追加 `--targets <CSV路径>`。情景CSV使用相同表头，仅接受
`ptau217_pg_ml` 的另外两个表列浓度；固定年龄、性别及APOE状态。`levers.json`
提供表列点的差异，不估计连续导数；涉及`<0.5`的差值为null。不得称为降指标获益或推荐目标。

不向用户索要全文、补充表、队列数据、代码、GEO或任何公共资源。数值已冻结在
`scripts/presets.py`，来源和未实现范围见 `references/contract.md`、`references/claims.md`。
不将eTable 8的平均性别/APOE条件冒充个人状态，不将p-tau217/Aβ42比值或其他p-tau检测代入。

每份报告保留以下原句，不给药物剂量，不提出开始或停止药物的指示：

> 边界: 仅为认知未受损者在指定检测平台和已印出组合下的人群模型查表值，不诊断阿尔茨海默病，不代表个人必然结局；情景差异不代表降低指标后的获益，不能据此开始或停用药物。
