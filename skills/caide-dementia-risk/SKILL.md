---
name: caide-dementia-risk
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes the original CAIDE dementia risk score from midlife age, sex, education,
  blood pressure, BMI, cholesterol and physical activity, with an optional APOE model. Use for
  CAIDE、痴呆风险评分、中年脑健康 or a person's request to explore how supplied target values change this published
  model. Separates the equation estimate from the cohort's grouped observed risk.
---

# CAIDE中年痴呆风险评分

依据 Kivipelto 等，The Lancet Neurology，2006，原版CAIDE两套模型。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 53 --sex female --out out
```

用户只提供自己的资料。无需用户提供论文、补充表、原始队列或作者代码；运行完全离线。

- 仅用39–64岁基线时期的资料。年龄为测量当时的已满周岁；各项须来自同一中年时期，不把老年当前化验混入旧资料。
- 默认模型1；用户明确要求且已有APOE ε4携带信息时加`--model 2`。模型2重新使用它自己的整套权重，不是模型1加基因分；不为运行基础模型要求基因检测。
- CSV/TSV列为`marker,value,unit`。输入与换算见`skill.json`，每个项目只保留一次。教育填已完成的整年数，未知项不能填0。
- `--sex`接受`male/female`或`男/女`，沿用论文分类。
- `physical_activity_active`填1表示每周至少两次闲暇体力活动，每次至少20–30分钟且出汗和气促；不满足填0。它不是步数或一般活动分钟数。
- `apoe_e4_carrier`只在模型2必填，至少一份ε4等位基因为1，无为0；不接收原始基因文件，也不推测未知状态。
- 目标文件可加`--targets targets.csv`，同样三列，只接受收缩压、BMI、总胆固醇、活动状态。只计算用户提供的情景，不自动设目标，不将年龄、教育、性别或APOE当作干预。

示意测量表（落在表4中等风险类别内的合成数值，并非论文刊载的单个病例）：

| marker | value | unit |
|---|---|---|
| education_years | 9 | a |
| sbp_mmhg | 150 | mmHg |
| bmi_kg_m2 | 30 | kg/m^2 |
| total_cholesterol_mmol_l | 7 | mmol/L |
| physical_activity_active | 0 | 1 |

输出`report.md`、`result.json`、`levers.json`；任何缺项、单位错误、超范围或非法类别退出3，并写`problems.json`，不保留旧结果。报告以论文卡片开头，展示逐项分数、总分、约20年方程估计及表3分组观察值；两种概率不能互换，群体置信区间不能冒充个人不确定区间。

血压、BMI、总胆固醇在**严格大于**表2切点时才加分；等于切点不加分。研究切点只表示研究中的分类，不得用作诊断或治疗阈值。结果是中年资料与晚年结局的观察性模型，不是短期复查效果指标。

每份报告保留以下原句，包括输入失败时：

> 边界：这是芬兰中年队列的观察性模型，估计以随后约20年存活并接受随访为前提；不是痴呆诊断，也未在本技能中验证为中国人群的准确个人概率。改变输入后的模型差值不等于干预获益，不能据此开始或停用药物。

参数出处与取舍见`references/contract.md`，原文访问记录与研究背景见`references/claims.md`。验证状态仅表示已复现原文算例，不等于临床有效性验证。
