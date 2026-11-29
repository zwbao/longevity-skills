---
name: diabetes-transfer-relative-odds
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes conditional relative odds of patient-reported pain or vision burden among
  older adults with diagnosed diabetes, using published group-specific transfer-learning odds ratios.
  Use when comparing age, sex, smoking, and, in RAND HRS groups, BMI and education against an explicit
  comparison profile. Produces a Chinese report and bounded scenario calculations.
---

# 糖尿病自报健康结局的条件相对优势比

适用对象：已确诊糖尿病、55岁及以上。使用 Wang 等 medRxiv 2026 预印本的补充表 S11–S12。

```bash
python3 scripts/personal_report.py --measurements current.csv --reference reference.csv --model gateway-charls --diabetes 1 --out out
```

两个CSV都用 `marker,value,unit`。先向用户确认比较资料和目标分组，不能默设一个“正常人”。

| 输入 | 单位 | 编码／要求 |
|---|---|---|
| age_years | a | 年龄；当前资料可用 `--age` 代替该行 |
| female | 1 | 男0、女1；当前资料可用 `--sex male/female/男/女` 代替 |
| smoking_status | 1 | 0目前、1既往、2从不吸烟 |
| bmi_kg_m2 | kg/m^2 | HRS必填，Gateway不接受 |
| education | 1 | HRS必填：1未高中毕业、2 GED、3高中毕业、4部分大学、5大学及以上 |

Gateway 模型：`gateway-charls`、`gateway-hrs`、`gateway-klosa`、`gateway-lasi`、`gateway-mhas`、`gateway-haalsi`、`gateway-share`、`gateway-elsa`。
结局为自报疼痛或视力损害至少一项。曾经吸烟包括目前和既往吸烟。

RAND HRS 模型：`hrs-black`、`hrs-hispanic`、`hrs-other`、`hrs-white`。
结局为自评视力一般或差。Black、White、Other 都是非西班牙裔类别。
分组须按研究场景选择，不根据姓名或外貌推断；Other 不能自动代表中国人。
`gateway-hrs` 和四个 `hrs-*` 的结局与协变量不同，不混用。

双方未输入的协变量必须理解为相同：Gateway 的糖尿病治疗、降压药、保险、PPP社会经济指标；
HRS 的财富、糖尿病治疗类型、Medicare、Medicaid、私人保险。
这是只改变指定特征的条件比较，不能解释成两个真实人物完整健康差异的预测。
不要求用户提交这些相同项，也不把缺项填零。

可加 `--targets targets.csv`，列同测量文件，仅接受本模式已有的 BMI 或吸烟状态。
吸烟状态只允许从目前吸烟变成既往吸烟；不能抹去吸烟史。
目标同时代入和逐项代入的结果、每项敏感度写入 `out/levers.json`。
年龄、性别和教育用于比较，不作为行为目标；药物不进入目标文件。
情景结果不是戒烟或减重的收益估计。Gateway 不能区分目前和既往吸烟。

技能自带公布的数值。不要向用户索要论文、补充材料、研究原始数据、训练结果或代码仓库。
运行无需网络，只用Python标准库。输入错误退出3，读取 `out/problems.json` 告诉用户缺什么或哪里填错。
成功产物为 `report.md`、`result.json`、`levers.json`。

报告先放论文卡片；保留分组、结局、比较方向、相同协变量假设和舍入限制。
不输出绝对概率、组合置信区间、临床风险等级或药物剂量。不能把横断面关联解释成未来风险。

每份报告原样保留：

边界：预印本，未经同行评审；结果是在同一分组模型、其他协变量相同条件下的关联优势比，不是个人患病概率、风险比、未来风险或改变行为后的因果效应，不能据此开始或停止用药。

来源、模型差异和验证范围见 `references/contract.md`、`references/claims.md`。
