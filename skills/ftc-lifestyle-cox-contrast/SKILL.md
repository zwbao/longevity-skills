---
name: ftc-lifestyle-cox-contrast
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes a conditional all-cause mortality hazard ratio between personal and
  explicit reference profiles using the Finnish Twin Cohort lifestyle Cox model without genetic
  predictors. Use for questions about smoking, activity, BMI, alcohol and mortality associations or
  hypothetical lifestyle comparisons. Requires sex, activity questionnaire responses, BMI, alcohol,
  smoking and education for both profiles; reports associations, not lifespan or absolute risk.
---

# 芬兰双生子队列生活方式 Cox 条件对照

用 Tynkkynen 等，GeroScience 2026 的补充表 S12 Model 8，计算当前资料相对指定参照资料的条件危险比。

## 用户命令

“用我的生活方式资料和我指定的参照资料，计算芬兰双生子队列模型的条件死亡危险比，并比较我提供的目标情景。”

## 执行

```bash
python3 scripts/personal_report.py --measurements current.csv --reference reference.csv --sex male --reference-sex male --age 60 --targets targets.csv --out out
```

`--age` 和 `--targets` 可省略。其他资料都必须齐全。当前及参照 CSV 都使用 `marker,value,unit`，接受清单中的中英文别名；不得替用户假定参照值。

| marker | 含义 | unit |
|---|---|---|
| walking_h_week | 每周步行问卷编码时长 | h |
| brisk_walking_h_week | 每周快走问卷编码时长 | h |
| jogging_h_week | 每周慢跑问卷编码时长 | h |
| running_h_week | 每周跑步问卷编码时长 | h |
| bmi_kg_m2 | 体质指数 | kg/m^2 |
| alcohol_g_day | 每日纯酒精克数 | g/d |
| smoking_category | 吸烟类别编码 | score |
| education_years | 教育年限编码 | a |

活动时长采用补充方法1990版问卷：无→0；每周不足半小时→0.25；半至1小时→0.75；2至3小时→2.5；4小时及以上→4。四项分别回答，缺项不能补零；只有明确回答“无”才填零。可用分钟表达同一编码，换算后仍须匹配编码值。论文没有覆盖的回答区间（例如1至2小时之间），不要自行补切点或取最近档；请说明无法按发表编码计算。单次活动问卷仅近似研究的长期活动资料，报告保留这点。

吸烟编码：0=从未，1=偶尔，2=既往，3=当前1–9支/日，4=当前10–19支/日，5=当前≥20支/日。0至5只是标签，不是风险等级或连续量。结合吸烟史判定，不能只看今天的支数。原问卷将一生未超过5–10包者列为从未吸烟；对边界不清楚的回答不猜测。电子烟等不能直接映射。

教育按芬兰问卷编码：未完成小学→3，小学→6，小学后至少一年→7，初中→9，初中后至少一年→10，高中毕业→12，高中后至少一年→13，大学学位→16。此处沿用原问卷分类，不将中国学历自动等同芬兰学制。

`--sex` 和 `--reference-sex` 接受 `male` / `female`。年龄只是记录背景；相对危险比在同一年龄时间尺度下计算，不能用它比较不同年龄的实际死亡危险。

`--targets` 用同样表头，只列要替换的活动时长、BMI、纯酒精量或吸烟类别。性别、教育经历及参照资料不能作为目标。有吸烟史者不能以“从未吸烟”为目标；既往吸烟类别也不代表戒烟后的即时效果。不从模型推导最低BMI、最高活动量或最佳饮酒量。

## 结果与缺项

成功写出 `out/report.md`、`out/result.json`、`out/levers.json`。报告先放论文卡片，再列当前与参照输入、条件危险比及目标情景。`levers.json` 提供当前各项数学敏感度、分类对照、单项目标变化及合并目标变化。所有目标都保持参照资料不变。

缺项、未知字段、错误单位、超范围或不合法编码：退出3，写 `out/problems.json` 及中文说明，并清除本次输出目录中的过期数值结果。向用户说明需要补哪项资料，不能用均值或零补齐。

参数已冻结在 `scripts/presets.py` 和 `references/s12-model8.csv`。不要向用户要论文、补充表、GWAS数据、基因检测文件或家庭随机效应。运行不联网。

## 必须保留的边界

边界：这是芬兰双生子观察性队列的条件关联，比较时假定年龄时间尺度和家庭随机效应相同；不是个人死亡概率、寿命预测或改变生活方式的因果效果，不能据此开始或停止用药。

模型含家庭随机截距，但同条件比值中抵消。没有公布的基线生存函数、随机效应估计和系数协方差不能补造；不输出绝对危险、组合HR置信区间或寿命。含PLS的正文Table 2与本技能不是同一模型。

查阅 [合同](references/contract.md)、[证据核对](references/claims.md) 和 [来源清单](references/sources.md)。
