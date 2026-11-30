---
name: tyg-index
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the triglyceride–glucose (TyG) continuous index from fasting glucose and
  triglyceride lab results using the literal printed equation. Use for questions about TyG or these
  two fasting measurements. Explains the unresolved scale discrepancy in the original paper and does
  not apply its diagnostic cutoff. Supports optional input scenarios without estimating treatment
  effects or disease probability.
---

# TyG 空腹血糖与甘油三酯指数

用户命令：用我的空腹血糖和甘油三酯计算 TyG，并说明结果能解释到什么程度。

收集同一次空腹采血的血糖、甘油三酯和各自单位。接收 `marker,value,unit`
三列 CSV，也支持中文表头「项目,结果,单位」。不能把随机或餐后血糖当作空腹血糖。
年龄和性别可选；年龄只用于适用范围提示，二者都不进入公式。
不要向用户索要论文、补充材料、群体数据或代码仓库。

```bash
python3 scripts/personal_report.py --measurements labs.csv --age 45 --sex female --out out
```

接收 mg/dL、mmol/L、mg/L；按清单换算。用实验室名称填写时必须注明单位。
单位、范围或数值不合要求，以及缺项时，退出码为 3，写入
`out/problems.json` 和说明报告，停止计算。

可加 `--targets targets.csv`，列格式相同，可只列一个目标输入。
`out/levers.json` 包含当前值的敏感度、各项单独替换和全部替换的数学变化。
不得把情景值自动推荐为健康目标，也不得将分数变化解释为干预效果。

输出 `out/report.md`、`out/result.json` 和 `out/levers.json`。
报告以论文卡片开头，语言为中文。`tyg_index` 是自然对数括号内除以 2
的连续指数；`interpretation_status` 固定表示尺度未核准、不分档。

原文的公式、表格和 4.65 切点存在尺度疑点。保留原文括号，不擅自改为
对数外除以 2，不应用切点，不声称已经复现。具体核查见
[产品合同](references/contract.md) 和 [证据核查](references/claims.md)。

每份报告必须保留：

> 边界: 本报告只给出原文公式的连续指数；公式与切点尺度尚未核准，不能据此诊断或排除胰岛素抵抗、推算个人患病概率，也不能据此开始或停止用药。
