---
name: personal-pm-movement-difference
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Uses personal particulate-matter exposure and the same person's usual exposure to
  calculate the observational model's next-day activity, sedentary-time and step-count differences.
  Applies when a user has personal PM2.5 or PM10 monitor readings and asks how an above-usual day
  relates to next-day movement. Supports fixed-baseline exposure scenarios and flags the preprint's
  PM10 rounding discrepancy.
---

# 个人颗粒物暴露与次日活动差值

用户命令：

> 用我的个人颗粒物监测日均值和本人同期均值，计算次日活动差值，说明研究边界。

## 输入与运行

只向用户要自己的个人监测值、同期均值及年龄。默认 PM2.5；明确监测的是 PM10 时使用 `--pollutant pm10`。两种暴露分别运行，结果不能相加。不要向用户要论文、补表、研究队列、气象数据或代码。

个人日均值包含夜间卧室数据；论文是每 15 分钟记录、最多五个完整日监测。同期均值是这一个人在同一监测期的日均值平均，不是全人群均值。只有单天值时，先补本人同期均值，不能代填。地区监测值、AQI、血液浓度不可用于本方法。

CSV 列为 `marker,value,unit`，需要 `daily_pm_ng_l` 和 `usual_pm_ng_l`。仓库单位表支持 `ng/L`：空气浓度 **1 μg/m³ = 1 ng/L**，因此设备若显示 μg/m³，保留原数值、单位列写 `ng/L`。转换由 agent 明确记录；不要把 ng/m³ 当成 ng/L。可接受 ug/L（乘 1000）、mg/L（乘 1000000），别名和转换均由 skillkit 处理。

运行 `python3 scripts/personal_report.py --measurements measurements.csv --age 66 --pollutant pm25 --out out`。年龄只用于范围提示；`--sex` 可选且不进入差值公式。年龄应使用用户实际年龄。

可加 `--targets targets.csv`，表头相同且只交 `daily_pm_ng_l`。目标是新的当天暴露值，固定当前同期均值；不接受把均值本身当目标。每次成功运行都生成 `report.md`、`result.json`、`levers.json`。有缺项、错单位或超范围则退出 3，写 `problems.json` 和无结果的报告，不保留上次的结果。

## 解释要求

报告开头保留论文卡片。输出是相对通常暴露的次日关联差值，不是次日总量，也不是因果效应。默认展示 PM2.5，PM10 是探索性分析。原研究来自 50–85 岁英国成人的短期、较低污染环境；年龄不在范围内要提醒。输入范围不是验证范围；偏差超过一个样本 IQR 时报告外推提示，不把二次曲线转折解释为益处。

本技能冻结 Bloomberg 等 medRxiv 2026 v1，不用后续期刊版本的参数替换预印本。补表 S1 已按 IQR / IQR² 缩放；方法和来源见 [contract.md](references/contract.md)。PM10 中高强度活动 +1 IQR 的打印结果不一致，必须保留说明。没有足够参数生成个人置信区间或联立的 24 小时时间分配。

每份报告原样保留：

> 边界: 预印本，未经同行评审；结果仅为观察性模型关联，不是个人次日活动预测、因果效应或运动处方，不能据此开始或停止用药。
