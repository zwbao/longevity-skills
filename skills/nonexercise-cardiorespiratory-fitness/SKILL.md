---
name: nonexercise-cardiorespiratory-fitness
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Estimates adult cardiorespiratory fitness in METs using the NASA non-exercise worksheet
  from age, sex, BMI, resting heart rate and self-reported physical activity. Use when someone wants a
  fitness estimate without exercise testing or wants to explore supplied input targets. Reports in
  Chinese and retains the unresolved printed-example discrepancy.
---

# 非运动测试心肺适能估算

按 Jurca 等发表于 American Journal of Preventive Medicine（2005）的 NASA 工作表估算。适用于提供完整输入的20至70岁成人；年龄范围外不计算。

## 一条命令

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 45 --sex male --out out
```

测量文件为 `marker,value,unit` CSV：BMI用 `bmi_kg_m2` / `kg/m^2`，静息心率用 `resting_hr_per_min` / `/min`，活动等级用 `activity_level` / `score`。支持清单中的中英文别名；性别参数接受 male/男、female/女。BMI可由个人体重kg除以身高m的平方取得，不能用体重代替。

原研究在平卧或半卧休息5分钟后测心电图心率，不要用运动心率或全天平均心率替代。正在使用影响心率的药物时，说明与原始样本不同；不能据此调整药物。

## 活动自评

请本人选择最能描述通常活动的一档，包含家务、照护、交通、工作和休闲。以下是图1分档的中文转述，不是本技能给出的运动处方：

| 输入等级 | 通常活动 |
|---|---|
| 1 | 除一般日常活动外，不活动或很少活动 |
| 2 | 每周至少5天低强度活动，每次至少10分钟，呼吸和心率略有增加 |
| 3 | 舒适节奏的快走、慢跑、跑步、骑车、游泳或类似有氧活动，每周20至60分钟 |
| 4 | 类似有氧活动，每周1至3小时 |
| 5 | 类似有氧活动，每周超过3小时 |

原文的60分钟在第3和第4档描述中交叠，不能仅凭周分钟数自动判档；让本人按整体描述选一档。输入是1至5的整数等级，不是SR-PA-0至4编码，也不是活动加分。

## 目标情景与结果

用户已给出目标时添加 `--targets targets.csv`，列与测量文件相同，可只含BMI、静息心率或活动等级中的任意几项；不替用户设目标。年龄和性别固定。输出 `out/report.md`、`out/result.json` 和 `out/levers.json`，含当前估计、逐项敏感度、全部目标同时代入和单项目标变化。活动等级使用离散比较。

输入错误退出3，生成 `out/problems.json` 和带论文卡片的问题报告，并清除旧结果。报告以论文卡片开头，包含MET、换算的最大摄氧量估计、活动项加分及验证缺口。

采用论文为个人应用选定的NASA工作表，不混合ACLS或ADNFS系数。无需在线下载，也不向用户索要论文、队列、补充表或代码。来源审计见 `references/claims.md`，合同和算例差异见 `references/contract.md`。

每份报告保留原句：

> 边界：这是横断面非运动测试回归估计，不是实测最大摄氧量，不能替代运动负荷试验、诊断或个人寿命预测；不能据此开始、停止或调整药物。
