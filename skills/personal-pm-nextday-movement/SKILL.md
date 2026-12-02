---
name: personal-pm-nextday-movement
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes next-day movement association contrasts from personal particulate-matter
  exposure deviations using published IQR-scaled linear and quadratic coefficients. Use when an older
  adult has personal PM2.5 or PM10 daily and monitoring-period means and asks about associated
  differences in steps, light activity, sedentary time, or moderate-to-vigorous activity.
---

# 个人PM偏差与次日活动

用户命令：用我的个人PM监测数据，算今天高于平常的暴露对应多少次日活动关联差值。

读取 `references/contract.md` 和 `references/claims.md`。系数已冻结在 `scripts/presets.py`，不要向用户索要论文、补表、研究队列或加速度计原始文件。

## 输入

- 年龄为50–85岁；选择 `--pollutant pm25` 或 `pm10`，两项浓度必须属于同一污染物。
- 使用个人佩戴设备监测的完整日均，含夜间放在卧室的读数。论文以15分钟读数求24小时均值，以同一人的五天监测期计算个人均值。不能使用室外站点值、AQI、仅清醒时段均值或另一个人的均值。
- `--source personal` 明确确认上述来源；不能从不明来源的数据猜测。
- CSV列为 `marker,value,unit`，必需项是 `pm_day_ng_l` 和 `pm_mean_ng_l`。当前仓库单位表没有立方米浓度，故文件使用等价的 **ng/L**：**1 μg/m³ = 1 ng/L，数值不变**。整理原始设备表时，将明确标为μg/m³的单位写成ng/L，保留数值；不要把单位不明的读数这样处理。脚本还接受ug/L（乘1000）和mg/L（乘1000000）；不接受ppm或没有单位的别名行。
- 0–1000 ng/L仅为录入合理性范围，不是论文拟合范围或污染安全阈值。
- `--sex`为可选上下文，不改变固定条件下的暴露差值。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 66 --sex female --pollutant pm25 --source personal --out out
```

CSV示例来自正文的暴露比较：

```csv
marker,value,unit
pm_day_ng_l,7.6,ng/L
pm_mean_ng_l,5.0,ng/L
```

可选 `--targets targets.csv` 使用相同列，只接受当日日均目标 `pm_day_ng_l`，个人均值固定。输出 `report.md`、`result.json`、`levers.json`；缺项、错单位、错误来源或范围不符退出3，并写 `problems.json`。修正输入后重跑。

## 解读

以固定个人均值为参照，按 `(当日日均−个人均值)/研究IQR` 代入多项式，只报告活动差值，不算绝对步数、个人概率或睡眠构成。两种污染物分别拟合，结果不能相加。

该实现以Bloomberg等2026年medRxiv v1为准。正文Table 2的PM2.5与PM10步数差值已复现；PM10的MVPA取整系数未精确复现正文，详情见合同。预印本一律保留draft，即使数值复现成功。期刊版本需另行逐项核对，不能自动替换。

超出零至正一IQR的情景标记为超出印出比较区间；该标记不是研究观察范围的判断。多项式的回转不得解读为高污染有益。不输出任意偏差的置信区间，不把目标情景当作减少污染后的因果效果，不给运动时长处方或药物剂量。

每份报告保留原句：

边界：这是预印本人群观察关联的公式换算，不是个人次日活动预测、因果效应、空气安全阈值或运动处方；不能据此开始、停用或调整药物。
