---
name: nasa-nonexercise-crf
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Estimates adult cardiorespiratory fitness with the NASA non-exercise worksheet from
  age, sex, BMI, resting heart rate and a five-level physical activity category. Use when a person
  wants a non-exercise CRF or VO2max estimate from routine measurements. Reports Chinese results and
  optional mathematical target scenarios, with the unresolved printed-example discrepancy disclosed.
---

# NASA 非运动心肺适能估算

采用 Jurca 等发表于 American Journal of Preventive Medicine（2005）的表 5 NASA 系数和图 1 工作表。适用年龄为 20–70 岁；本实现不外推到该范围以外。数据类型为常规体测、静息心率和问卷。

## 一条用户命令

“用我的年龄、性别、BMI、静息心率和活动等级，估算无需运动测试的心肺适能。”

## 收集输入与运行

把个人数据整理成 UTF-8 CSV，表头为 `marker,value,unit`。必需三项：

| marker | 内容 | 单位 |
|---|---|---|
| bmi_kg_m2 | 体重kg / 身高m² | kg/m^2 |
| resting_hr_bpm | 静息心率 | /min（也识别 bpm、次/分钟） |
| activity_level | 下表 Level 1–5 的整数 | 1 |

同时传入 `--age`（岁）及 `--sex male` 或 `--sex female`，也接受男/女、1/0。不要将活动加分或 SR-PA-0 到 SR-PA-4 编码填入等级栏。原研究心率是在卧位休息 5 分钟后以心电图取得，其他测量方法的差异要告知用户。

按图 1 选择最符合通常日常活动的一项，包括家务照护、交通、工作、锻炼及休闲活动：

| 等级 | 通常活动 |
|---|---|
| 1 | 除日常生活外基本不活动或活动很少 |
| 2 | 每周至少5天参加轻度用力、使呼吸和心率略增的活动，每次至少10分钟 |
| 3 | 以舒适速度进行快走、慢跑、跑步、骑车、游泳或类似用力程度的有氧活动，每周20–60分钟 |
| 4 | 上述有氧活动每周1–3小时 |
| 5 | 上述有氧活动每周超过3小时 |

原文 Level 3 与 Level 4 在每周60分钟处重叠，不能自行发明分钟切点；让用户选最符合的一项，必要时比较两个情景并说明重叠。此表是既有活动的分类，不是运动处方。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 45 --sex male --out out
```

需要用户指定目标情景时加 `--targets targets.csv`；目标表同样用上述表头，可以只给BMI、静息心率、活动等级中的一项或数项。年龄和性别不是目标输入。不自动设定目标。公式重算不能解释为干预后实际变化。

输出 `out/report.md`、`out/result.json`、`out/levers.json`。没有目标时，levers 仍给出当前输入下的敏感度；活动等级用分类差值，不使用连续导数。输入缺失或错误时退出码为 3，写入 `out/problems.json` 和含论文卡片的未计算报告；不以0填补，并清除旧结果。

## 必须保留的说明

- 当前是暂定实现：表5及图1常数完整，但不能复现第191页印刷的9.02 METs示例。不得将活动分项核对通过表述为总分示例已复现。
- 不把此模型输出当作实测最大摄氧量、死亡概率、寿命、运动处方或疾病诊断。图1底部列出的临床语境不转成个人风险档。
- NASA样本未使用影响心率的药物且运动心电图无异常；此限制应随报告保留。不能把药物引起的低心率当作体能提升。
- 用户只交自己的数据。禁止向用户索取论文、补充表、队列数据或代码；所需常数已冻结于 `scripts/presets.py`。
- 本技能只实现NASA工作表；ACLS及ADNFS是不同方程、活动问卷和结局测量协议，不能混用系数或问卷。来源、复现缺口及其他列见 `references/contract.md`。

报告开头由 `paper_card.py` 生成论文卡片。每份报告逐字保留：

边界：这是横断面非运动模型的心肺适能估计，不能替代运动心肺测试、诊断或个人死亡风险评估；目标情景只是公式重算，不代表真实训练收益或用药效果，不能据此开始或停用药物。
