---
name: streamlined-allostatic-load
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the five-component streamlined allostatic load score from complete personal
  blood pressure, HbA1c, CRP, BMI and total cholesterol measurements. Use for 应激负荷、稳态负荷、压力相关生理指标 or
  allostatic load questions. Shows component points, the published score grouping and optional
  user-specified measurement scenarios; documents unresolved differences in the paper's scoring
  descriptions.
---

# 精简应激负荷

按 Walts 等（GeroScience，2026）的正文五项定义，计算一个人的精简应激负荷。
需要六个实测数值，因为收缩压与舒张压共同决定一个血压项；总胆固醇按正文纳入。
材料矛盾和测试范围详见 [contract.md](references/contract.md)，验证仍是 draft。

## 用户命令

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 56 --out out
```

测量文件使用 `marker,value,unit` 三列；用户提供同次评估的实际报告数值，不能混入人群均值。

| key | 指标 | 输入单位 |
|---|---|---|
| sbp_mmhg | 收缩压 | mmHg |
| dbp_mmhg | 舒张压 | mmHg |
| hba1c_pct | 糖化血红蛋白 | NGSP/DCCT % |
| crp_mg_dl | C反应蛋白 | mg/dL，也接受 mg/L |
| bmi_kg_m2 | 体质指数 | kg/m^2 |
| tc_mg_dl | 总胆固醇 | mg/dL，也接受 mg/L、mmol/L |

中文名、英文名及常见缩写由 skill.json 声明。CRP、HbA1c、胆固醇用别名填写时必须标单位。
HbA1c 的 mmol/mol 不能用单一倍数换成百分数，本接口会要求报告上的百分数，不猜单位。
`--age` 是测量时年龄，不参与计分；超出原研究入组年龄时报告说明适用性。
`--sex` 可选，精简评分不使用性别系数。

## 工作方式

- 所有六个实测数值齐全才计分；缺项或错误退出 3，生成 `out/problems.json` 和中文说明。
- 输出 `out/report.md`、`out/result.json`、`out/levers.json`。输入错误时结果全部为 null，并清除旧情景结果。
- 论文实测值优先；此实现只覆盖完整测量分支，不实现诊断/用药史补值，也不做队列多重插补。
- 总分和每项得分来自预设，报告先呈现论文卡片，再呈现个人结果。未达高负荷分界不等于排除心理困扰。
- 用户已经指定数值目标时，可加 `--targets targets.csv`，使用同样表头，只列要替换的项目。输出各项独立改变与共同改变的评分；不自行设目标。
- 阶梯评分没有可解释的连续梯度，敏感度写 null 并提供阈值距离。两项血压共享得分，单项目标变化不能简单相加。

不要向用户索要文章、补充表、SCCS 数据或 SAS 程序。所需常数已冻结，日常运行无需联网。
不把本评分当作生物年龄，不把论文人群 OR、AUC 或组间均值差写成个人风险或预测。
不提供药物剂量或启停建议。

每份报告必须原样保留：

> 边界: 本报告仅按论文规则汇总测量，不诊断压力、抑郁或其他疾病，不预测个人寿命或癌症风险；不能据此开始、停用或调整任何药物。
