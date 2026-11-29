---
name: gait-quantile-linear-contrast
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example.
  用个人BMI或平均握力与论文参照值、用户目标作单指标对比，换算三年后步速条件分位数的关联差及系数不确定区间。适用于询问体重或握力差异与后续步行功能的关系；不计算个人未来步速，不把观察性关联解释为干预收益。
---

# 步速分位数的线性关联对比

用户命令：

> 用我的BMI或平均握力，看看相对论文参照值、以及达到我给定目标时，三年后步速的关联差是多少。

先确认基线年龄45–85岁、社区居住、ADL/IADL均独立。每次选一个指标。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 65 --independent 1 --predictor bmi --quantile 16 --targets targets.csv --out out
```

测量表和可选目标表均为 `marker,value,unit` 三列CSV。BMI使用 `bmi_kg_m2`，单位 `kg/m^2`；平均握力使用 `grip_kg`，单位 `kg`，也接受 `lb`（精确乘0.45359237）。中文别名与英文指标名见清单。带单位的规范键可省略单位列内容；使用别名时须写单位。

`--predictor bmi`（默认）可选 `--quantile 16|50|78`；`--predictor grip` 仅支持16。分位数是模型的条件分位数，不是用户当前步速的百分位，不能根据当前步速自动选模型。年龄与可选 `--sex male|female` 不进入此单项差值；同一人在情景对比时这些条件保持不变。`--independent 1` 表示已确认社区居住且ADL/IADL均独立，不能默认替用户确认。

无目标表时仅与表3的Q25作对比：BMI 24.3 kg/m²、平均握力25.3 kg。它们不是健康阈值或推荐目标。目标表只能包含与本次测量相同的指标。不要把最大握力报告当作平均握力，也不要猜测原始试次的汇总方式。

报告开头保留论文卡片；`result.json` 给出当前值相对固定参照的差，`levers.json` 给出每单位关联斜率、目标相对固定参照及目标相对当前值的差。正值表示该条件分位数高于比较情景，负值表示低于比较情景，不代表个人增减速。

全部采用表2系数，不能混用表3不一致的BMI第50、78分位系数。握力第78分位涉及交互项，不补成零、不套用第16分位系数。缺失、错单位、范围错误及不支持的组合均退出3并写出 `out/problems.json`，不留下旧结果。

不向用户索要论文、补充PDF、CLSA队列数据或研究代码。此方法的常数已经冻结在 `scripts/presets.py`；完整模型缺失的截距、样条及交互项无需用于这里的单项差值，也不能凭此声称已恢复完整模型。

每份报告保留以下原句：

> 边界：这是加拿大社区居住、基线日常及工具性日常活动独立的45–85岁成人队列中的条件分位数关联对比，不是个人三年后步速、三年内步速变化或改变BMI、握力后的因果收益；不能按当前步速把个人归入某个分位模型，也不用于诊断或用药决策，不能据此开始、停用或调整药物。

来源与复现误差见 [产品合同](references/contract.md) 和 [证据核对](references/claims.md)。
