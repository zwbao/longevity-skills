---
name: nhats-hba1c-regression
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes two NHATS HbA1c regression estimates from an older adult's age, sex, homebound
  status, mental health screens and social questionnaire. Use when a person with diagnosed diabetes
  asks how their questionnaire maps to the published glycemic association models or a hypothetical
  scenario.
---

# NHATS 老年糖尿病 HbA1c 关联模型

按 Iregbu 等（GeroScience，2026）的表5和附录表8分别计算条件均值估计。
仅适用于已确认符合研究条件的美国 Medicare 社区居住老年糖尿病人群。
本方法没有完整个人预测示例复现，不能替代 HbA1c 化验。

用户命令：

> 按 NHATS HbA1c 关联模型，用我的年龄、性别和问卷计算两个研究估计值；如我提供情景文件，再比较情景差异。

## 收集和执行

按 [输入口径](references/input-guide.md) 收集个人的全部问卷数据，保存为
`marker,value,unit` CSV；不要将未知编码成0。年龄、模型性别和适用条件通过参数传入。
只有已确认年龄至少65岁、诊断糖尿病、社区居住而非机构居住且为美国 Medicare
受益人时，才能使用 `--eligible 1`。条件不符或未知不得代填。

从技能目录运行：

```bash
python3 scripts/personal_report.py --measurements questionnaire.csv --age 70 --sex female --eligible 1 --out out
```

此命令中的年龄和性别只是调用格式示意，必须换成个人真实信息。
两模型自动同时计算，无需选择参数集。可加 `--targets targets.csv`，列与问卷相同，
允许部分问卷情景输入；不允许把年龄、性别、族群或适用条件作为目标。
情景不会改变原始报告结果，更不会自动选出“最佳”输入。

只需要个人问卷；禁止向用户索要论文PDF、补充表、NHATS队列、SAS代码、样本权重或外部数据库。
全部系数已冻结在 `scripts/presets.py`；不会在运行时联网。
SSI、Medicaid、食物券按美国项目原定义收集；不要自动映射中国医保、低保或普通送餐。

## 输出

- `out/report.md`：中文论文卡片、两模型结果、实际输入和可选情景。
- `out/result.json`：两个 HbA1c 百分数估计。
- `out/levers.json`：各输入的离散敏感度、指定情景和单项变化；属于关联模型算术。
- 输入错误时退出码3，生成 `out/problems.json`，结果为null，停止出数。

报告必须保留：

> 边界: 这是横断面关联模型的暂定研究读出，不是实测 HbA1c、诊断或个人血糖目标；假设情景不是干预效果，不能据此开始或停止药物。

不能将焦虑或共病的负系数解释为保护作用，不能把较低估计值自动解释为更健康。
不给剂量，不生成启停药建议，不输出个体预测区间（原文没有完整协方差矩阵或残差预测参数）。

依据与局限见 [产品合同](references/contract.md)、[证据核对](references/claims.md)、
[系数表](references/coefficients.md)。
