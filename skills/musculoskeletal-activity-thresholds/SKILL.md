---
name: musculoskeletal-activity-thresholds
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares a source-confirmed, study-comparable overall activity acceleration summary
  with separately printed osteoporosis and sarcopenia thresholds. Use when a person has this
  research-compatible measurement and wants its numerical position and difference, or a user-specified
  hypothetical comparison. Does not estimate disease risk or process raw wearable signals.
---

# 活动加速度与肌骨研究阈值的比较

用户命令：「把我的整体活动加速度分别与这项肌少症和骨质疏松研究的阈值比较。」

## 先核对测量来源

只接受与正文5.5所述 overall level of physical activity measured by accelerometer
同定义的整体汇总值。论文没有完整说明设备、佩戴、有效日或重力去除算法，也未明确
UKB字段号；不得凭常见UKB处理流程补写这些条件。

来源需明确确认测量定义可比，才可填 `--protocol paper-comparable`。不要自动填此参数。
普通手环的步数、活动分钟、MET、峰值或含静态重力的三轴幅值，不能直接使用。
可比性不明时，返回缺失测量来源问题，不生成数值读出。

## 准备输入并运行

CSV表头为 `marker,value,unit`。规范键是 `activity_gravity_ratio`：整体活动加速度除以
重力加速度的无量纲比值，单位写 `1`。研究报告中的 milli-gravity 数值需精确除以1000；
例如35 milli-gravity写为 `activity_gravity_ratio,0.035,1`。
也接受该重力比的百分数，`%` 的精确换算因子为0.01。这里的milli-gravity不是质量mg，
`g`也不是可以混用的质量克；脚本拒绝这两种含混输入，不自行猜测。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --protocol paper-comparable --out out
```

同定义的假设值使用 `--targets targets.csv`，格式相同；`--age`、`--sex`仅为兼容接口，
不参与计算。程序使用skillkit读取单位和别名，缺项、错误单位、非法范围或未确认来源时
退出3并写 `out/problems.json`；成功写 `report.md`、`result.json` 和 `levers.json`。

## 读出和边界

两个印出阈值分别比较，不合成一个“达标值”。差值是输入减对应阈值；正负号仅表示位置。
恰好等于印出阈值时单独显示，不猜测作者如何处理相等值。阈值及其有效数字来自正文2.6，
不是本技能拟合的结果。实现见 `scripts/presets.py`。

报告开头必须有论文卡片和“仍在验证”说明。论文没有个人算例，因此保持validation draft。
补表S56中的人群效应不能转写成这个人的概率或达标后的风险下降。

禁止向用户索要UKB数据集、补充表、原始论文或作者代码；相关材料已核查，见references。
原始加速度预处理、设备校准、疾病诊断、蛋白组或代谢组预测不属于此工具。

每份报告原样保留：

> 边界: 这是观察性研究阈值的数值比较，不是肌少症或骨质疏松诊断、个人患病概率、运动目标或因果获益预测；高于阈值不表示有害或应减少活动，也不能据此开始或停止任何药物。
