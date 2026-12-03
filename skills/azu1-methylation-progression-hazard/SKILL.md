---
name: azu1-methylation-progression-hazard
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes the AZU1 cg10752406 whole-blood methylation Cox hazard ratio between a
  person's baseline data and an explicitly supplied reference, using age, sex, APOE ε4 allele count,
  MMSE and education. Use for questions about this methylation marker and cognitive progression in CU
  or MCI. Reports relative hazards and optional input scenarios in Chinese; does not estimate absolute
  dementia probability or brain age.
---

# AZU1 甲基化与认知病程进展的模型对照

使用 Lukacsovich 等发表于 Genome Medicine（2026）的表 3 连续 β 值 Cox 模型。
数据类型：全血甲基化检测、APOE 基因型、认知量表及临床资料；不能只凭常规体检运行。

## 一条用户命令

“用我的全血 cg10752406 甲基化、APOE ε4 等位基因数、基线 MMSE、受教育年数、采血时年龄和性别，与我指定的参照资料比较认知病程进展的模型危险比。”

## 输入与运行

先确认当前基线为认知未受损（CU）或轻度认知障碍（MCI），且参照资料也属于 CU/MCI 情境；已确诊 AD 不适用。
参照可为用户明确选定的另一份基线资料或假设情境，必须逐项给全。
两次测量的数学比较不能解释为干预改变了此人的病程。
不得擅自填入人群均值、健康目标或全零参照。

当前 `measurements.csv` 表头为 `marker,value,unit`，包含：

| marker | 含义 | 单位 |
|---|---|---|
| cg10752406_beta | 已质控、标准化的全血甲基化 β 比例 | 1（0–1），也收 % |
| apoe4_count | APOE ε4 等位基因数 | 1，整数 0、1 或 2 |
| mmse_score | 基线 MMSE 总分 | score，整数 0–30 |
| education_years | 已完成的受教育年数 | a |

`reference.csv` 使用相同表头，包含以上四项，另加 `age_years`（a）和
`male_indicator`（1，0=女性、1=男性）。当前年龄和性别从命令行输入。
从基因型读取 ε4 数量；只知道“携带”不足以区分一份和两份，不能猜。
β 值不是 M 值，也不是原始 IDAT 强度；不要从 PDF 图形、脑组织值或其他 CpG 替代。
全血预处理和批次应具有可比性。本技能不重做芯片预处理，不将其他认知量表换算为 MMSE。

```bash
python3 scripts/personal_report.py \
  --measurements measurements.csv --reference reference.csv \
  --age 74 --sex female --stage cu --out out
```

年龄仅为命令格式示意，请替换为实际采血时年龄；`--sex` 收 female/male 或女/男，
`--stage` 收 cu/mci。输入范围用于防错，不代表已验证适用于整个范围。
缺项、错误单位、非数值、无效编码或超范围时退出 3，读取 `out/problems.json` 告知用户缺什么，不能补零。

`--targets targets.csv` 可给出六项模型输入的任意子集，使用参照文件的相同表头、键及单位。
这是数学情境，不是推荐目标：不得把甲基化升高或 MMSE 分数变化写成干预效果。
遗传、性别、年龄和既往教育信息更不是治疗目标。

## 输出

- `out/report.md`：中文论文卡片、当前和参照数据、模型危险比、适用范围和边界。
- `out/result.json`：危险比及其自然对数；输入错误时数值为 null。
- `out/levers.json`：各输入的敏感度，以及指定情境同时和单独替换后的变化。

模型合并 CU→MCI/AD 与 MCI→AD，不输出分阶段的独立概率；危险比不是累计风险比。
论文无基线生存函数，不输出绝对发病概率、发病时间、风险等级或脑龄。
复现范围为表 3 的逐项 HR；未复现完整个人预测，也未验证临床校准。
不要把研究人群样本量、P 值、FDR 或图 S4 生存率当作个人结果。

## 公开材料与边界

表 3 的小型数值转录已冻结在 `data/table3.json`；计算系数在 `scripts/presets.py`。
来源、补充表列名、代码差异见 `references/`。运行无需联网。
禁止向用户索取论文、补充表、GEO、ADNI 队列或作者本地 RDS 文件；只需用户自己的输入和明确参照。

每份报告保留原句：

> 边界: 这是观察性研究模型相对指定参照的危险比，不是个人绝对发病概率、诊断或治疗效果；不能据此开始、停止或调整药物，也不能把改变甲基化或量表得分解释为降低患病风险。
