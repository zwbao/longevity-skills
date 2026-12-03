---
name: walking-relative-mvpa-threshold
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes an individualized moderate-to-vigorous physical activity energy-expenditure
  cut-point from usual-walking net PAEE using the published 142/187 scaling. Use when a person has a
  processed usual-pace walk-test PAEE measurement and asks about relative versus absolute activity
  intensity. Does not infer PAEE from steps, calories, heart rate or walking distance, or predict
  functional decline.
---

# 常速步行标定的相对活动强度切点

输入是用户自己的、已经按研究方法处理的常速步行净活动能耗率（PAEE），单位 J/kg/min。不是运动总热量，也不是含基础代谢的总能耗。研究使用室内20米走廊、自选通常速度的改良六分钟步行测试；不能把尽可能快走的标准六分钟测试混用。若只有距离、心率、步数或原始加速度，说明尚缺处理后的PAEE，不自行猜算。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 80 --out out
```

测量文件为 `marker,value,unit` 三列，项目键为 `walking_paee_j_kg_min`；也识别“常速步行PAEE”和 `walk-test-derived PAEE`。接受 J/kg/min 或 kJ/kg/min（后者乘1000）。年龄和性别可选，不进入公式。基线只有75、80、85岁三个组；其他年龄计算只展示公式，不能视作该年龄已验证。

公式及固定常数在 `scripts/presets.py`。不重新用用户或新队列均值替换论文的187。此方法是测量标定，不是可用于设定健康目标的风险模型，因此没有 `--targets`；切点升高并不表示应把步行能耗设得更高。

输出 `out/report.md`（中文、论文卡片在前）和 `out/result.json`。输入缺失或错误时退出3，写 `out/problems.json` 和说明报告，不保留旧计算结果。输入的工程范围不是正常参考区间。

不向用户索要论文、补充表、AGNES人群数据或公开代码；本技能所需固定参数已核对并保存在本地。正文及全部补充表、图的核对范围见 `references/claims.md`。

必须保留报告边界原文：

> 边界：这是研究中的活动强度标定，不是运动处方；不能据此预测个人功能衰退、证明运动的因果收益，或决定开始、停止任何药物。

正文没有个人切点算例，validation为draft。均值归一化测试只核对计算锚点，不复现论文的回归或功能结局预测。
