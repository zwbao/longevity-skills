---
name: walk-calibrated-mvpa-threshold
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates an individual relative moderate-to-vigorous physical activity threshold from
  net energy expenditure measured during a self-paced six-minute walking test. Use for older adults
  with study-compatible walking PAEE measurements who want to compare relative and absolute intensity
  thresholds. Reports the calibration in Chinese.
---

# 惯常步行校准的相对活动强度阈值

用户命令：“我 80 岁，请用 measurements.csv 里的惯常步行净活动能耗率，算相对中高强度活动阈值。”

适用于测量时 75–85 岁、已有研究口径步行净活动能耗率的用户。来源为 Hyvärinen 等，2026，doi:10.1093/gerona/glag219，Methods / Exposure。

用户只提供自己的测量和年龄；性别可作背景，但不参与计算。禁止索要论文、补充表、队列数据或公式文件。公式已冻结，运行时无需联网。

测量文件为 CSV 或 TSV，列名 `marker,value,unit`。必需字段 `walk_paee_j_kg_min`：室内走廊、自己惯常速度的改良六分钟步行测试所估计的净活动能耗率，单位 J/kg/min；支持 kJ/kg/min，以精确因子 1000 换算。支持中英文名称见 skill.json。该量不是含基础代谢的总能耗，不是六分钟能耗总和，也不是一般六分钟尽力步行测试的距离。不要从步数、心率、距离、手表热量或 MET 猜算这个输入。

执行 `scripts/personal_report.py`，参数为 `--measurements measurements.csv --age 80 --out out`。可选 `--sex` 仅保留接口兼容，不改变计算。研究基线为 75、80、85 岁三个年龄组；75–85 岁连续范围是工具的使用限制，不代表中间年龄已有单独验证。

输出 out/report.md 和 out/result.json。报告先放论文卡片，再给相对阈值与固定绝对阈值；不计算活动段、全天能耗、功能衰退预测或个人风险。缺项、单位错误、非有限值或超范围时退出 3，读 out/problems.json 说明需要补齐或纠正的测量，不填零。

本工具是测量阈值换算，不是以可改变输入预测健康结局的模型；不设目标优化或 levers。阈值不能作为运动强度目标或安全判定。

每份报告保留：

> 边界: 本报告仅按研究方法换算活动强度阈值，不是运动处方，不预测个人身体功能变化、失能概率或寿命；不能据此开始、停用或调整药物。

验证为 draft：正文和补充材料没有个人阈值输入—输出算例。均值校准核对不作为个人算例复现。详见 references/contract.md 和 references/claims.md。
