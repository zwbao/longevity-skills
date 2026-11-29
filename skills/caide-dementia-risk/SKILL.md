---
name: caide-dementia-risk
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Calculates the original CAIDE midlife dementia risk score and score-based 20-year
  risk estimate from blood pressure, cholesterol, BMI, education, physical activity, age and sex, with
  an optional APOE model. Use for CAIDE, 中年痴呆风险评分、血压血脂与远期认知风险、或CAIDE目标情景比较。
---

# CAIDE 中年痴呆风险评分

用户命令：用我的中年体检资料计算 CAIDE 痴呆风险评分。

## 输入

测量时期的年龄用 `--age`（39–64整数周岁），性别用 `--sex male/female` 或男/女。
CSV/TSV 的列为 `marker,value,unit`。必须提供同一中年评估时期的：

| marker | 含义 | unit |
|---|---|---|
| education_years | 已完成的受教育年数，整数 | a |
| sbp_mmhg | 收缩压 | mmHg |
| bmi_kg_m2 | 体质指数 | kg/m^2 |
| total_cholesterol_mmol_l | 总胆固醇，不是LDL或HDL | mmol/L |
| active_binary | 达到论文活动定义填1，否则0 | 1 |
| apoe4_binary | 已知携带ε4填1，已知不携带填0；仅APOE版需要 | 1 |

活动定义：每周至少两次休闲活动，每次至少20–30分钟且引起出汗和气促。这是问卷分类定义，不是运动处方。未知活动情况不能当0；没有基因检测不能当不携带。不要为运行基础版要求基因检测。

总胆固醇可填mg/dL，收缩压可填kPa，按清单中的固定因子换算。用户只需个人表格，不要向用户索取论文PDF、补充表、队列或代码。

## 执行

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 47 --sex female --out out
```

默认 `--model basic` 为原文Model 1。用户有明确APOE状态并选择该版时加 `--model apoe`，按Model 2整套权重计算，不是在基础版上简单加遗传分。

用户提供目标时，加 `--targets targets.csv`（同样三列，允许部分项目）。仅接受收缩压、BMI、总胆固醇、活动状态；不自行替用户设目标，不更改教育、性别、年龄或基因。输出 `levers.json` 包含所有输入的分档敏感度、每个目标单独达成及同时达成的结果。同一分档内数值变化不改变评分。

## 输出和解释

- `report.md`：中文论文卡片、逐项分数、总分、20年风险方程估计、原队列分组观察比例、目标情景。
- `result.json`：清单声明的计算值。
- `levers.json`：阶梯模型的分档对照，不是导数或治疗收益。
- 缺项、错单位、超范围、未知项目或二元值不合要求：退出3，写 `problems.json`，不输出结果数值。

输入年龄超出原队列范围时不外推。中年旧数据的结果不称为“从今天起20年”的预测。基线存活者选择、芬兰来源和未作中国人群再校准的限制必须保留。没有使用用药状态修正评分。

每份报告必须保留：

> 边界: 这是芬兰中年人群模型的估计，适用于存活至约20年后的人群；不能诊断或排除痴呆，不能保证个人未来结局，目标情景差值不代表干预效果，不能据此开始或停止用药。

参数、资料访问记录和六例复现说明见 `references/contract.md`；研究设计和证据边界见 `references/claims.md`。
