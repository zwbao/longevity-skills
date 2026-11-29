---
name: nonexercise-cardiorespiratory-fitness
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Estimates adult cardiorespiratory fitness from age, sex, BMI, resting heart rate and
  self-reported activity using the NASA, ACLS or ADNFS non-exercise regression. Use for non-exercise
  fitness estimates, MET estimates, or user-specified input scenarios; reports in Chinese and
  preserves the published worked-example discrepancy.
---

# 非运动测试心肺适能

用 Jurca 等（2005）的回归模型估算最大心肺适能。适用于20–70岁成人；默认NASA工作表，其他模型必须使用各自的活动量表。先向使用者说明：完整算例尚未复现，本技能为暂定。

## 一条命令

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 45 --sex male --out out
```

`measurements.csv` 使用 `marker,value,unit` 三列，提供 `bmi_kg_m2`（kg/m^2）、`resting_hr_bpm`（/min，也识别bpm、次/分）、`activity_level`（score，整数1–5）。支持清单中的中英文别名。BMI使用已测量身高体重算出的值；本接口不收身高体重替代项。性别按论文编码：female/0/女，male/1/男。静息心率应对应卧位休息5分钟后的测量，不用运动中或峰值心率替代。

## 模型与活动等级

默认 `--model nasa`，采用图1的工作表。显式选择 `--model acls` 或 `--model adnfs` 时，按表1对应列重新确认活动等级，不能直接沿用另一套量表的等级。模型不因哪一个估计更高而切换。

| 等级 | NASA（图1） | ACLS（表1） | ADNFS（表1，过去4周） |
| --- | --- | --- | --- |
| 1 | 除日常生活外基本不活动或很少活动 | 无活动 | 至少中等强度活动0–4次 |
| 2 | 每周至少5天，每次至少10分钟低强度活动，呼吸及心率略增 | 参加步行、慢跑、跑步以外的运动或休闲活动 | 至少中等强度活动5–11次 |
| 3 | 快走、慢跑、骑车、游泳等有氧活动或相当强度活动每周20–60分钟 | 步行、慢跑或跑步每周至多10英里 | 中等强度活动至少12次 |
| 4 | 相当强度有氧活动每周1–3小时 | 步行、慢跑或跑步每周10–20英里 | 混合中等及高强度活动至少12次 |
| 5 | 相当强度有氧活动每周超过3小时 | 步行、慢跑或跑步每周超过20英里 | 高强度活动至少12次 |

这些是问卷类别的说明，不是运动处方。图1要求选最符合通常活动模式的一项，涵盖家务、照护、通勤、职业、锻炼和休闲活动。原文相邻档在60分钟、10英里等边界有重叠；由本人选择最符合的一档，脚本不从时长或步数自动推断。

## 目标情景与输出

有本人提供的BMI、静息心率或活动等级目标时，追加 `--targets targets.csv`，表头和单位与测量文件相同，只需填写希望改变的项。不接受年龄或性别目标，不自行设定目标。

- `out/report.md`：中文论文卡片、个人估计、适用范围、目标情景及边界。
- `out/result.json`：MET、等价最大摄氧量、活动项和模型名。
- `out/levers.json`：连续输入的公式斜率、性别编码差、活动等级各选项的差，以及每个目标单独和一起代入的结果。离散活动等级不计算连续导数。
- 缺项、无效值、错误单位或不合法目标：退出码3，写 `out/problems.json`；失败重跑会清除旧结果。

不向使用者索取论文PDF、补充表、代码仓库或队列数据；所需系数已冻结在 `scripts/presets.py`。不生成健康等级、死亡风险或药物建议。低估计值也不直接套用图1中的临床预后表；该表不是本模型验证过的个人诊断规则。

## 报告必须保留

边界：这是横断面回归模型的心肺适能估计，不是运动试验实测值；不能据此诊断疾病、判断运动安全、预测个人寿命或决定开始或停止用药。目标情景仅表示公式变化，不代表改变输入就能获得相同的真实收益。

第191页示例的9.02 MET无法由表5/图1系数复现。详见 `references/contract.md`，不能通过修改系数或放宽容差把这一例宣称为已复现。
