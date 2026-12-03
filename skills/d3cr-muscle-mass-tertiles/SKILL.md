---
name: d3cr-muscle-mass-tertiles
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the D3Cr muscle-mass/body-weight ratio and separate absolute and relative
  muscle-mass tertiles using the WHI postmenopausal-women reference cutpoints. Use when a
  postmenopausal woman has a laboratory D3-creatine dilution muscle-mass result and body weight and
  wants to archive her research-relative category.
---

# D3Cr 肌肉量三分位归档

用户命令：「我已绝经，有 D3Cr 肌肉量和体重报告，帮我按研究分档。」

需要用户自己的 D3Cr 稀释法肌肉量（kg）、体重（kg）、年龄、性别及已绝经确认。
D3Cr 检测属于专门实验室测量，不是常规尿肌酐或家用体脂秤读数。
不能用 DXA 瘦体重、BIA 肌肉量或四肢瘦体重代替，也不执行尿样稀释算法。

## 运行

准备 `marker,value,unit` 三列 CSV/TSV，指标键为 `d3cr_muscle_mass_kg`、`body_weight_kg`。
支持清单中的中英文别名、g 和 lb 的精确单位转换。输入必须明确单位。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 84 --sex female --postmenopausal yes --out out
```

年龄、性别与绝经状态只控制适用范围，不改变切点。男性、未绝经或状态未确认时停止；
年龄超出研究观察范围时明确提示外推。不要向用户索取补充材料、论文 PDF、WHI 原始队列或分析代码。
公开切点已冻结在 `scripts/presets.py`，运行不需要联网。

## 输出

`out/report.md` 以论文卡片开头，随后给出肌肉量/体重比、百分比，以及独立的绝对量和相对量三分位组。
`out/result.json` 保存四项输出。判断使用未显示舍入的数值，等于切点时归入较高组。
输入缺失、单位错误或数值不合理时退出码为 3，并写 `out/problems.json`，不保留上次计算结果。

只做研究分组归档，不提供目标优化或个人风险方程；不把组均值、患病率比当作个人预测。
验证为 draft：印出切点可实现，但没有个人输入—输出算例。详见 [合同](references/contract.md) 和 [材料核对](references/claims.md)。

每份报告保留：

> 边界: 本结果仅将 D3Cr 稀释法肌肉量放入该研究的三分位组，不是肌少症诊断、个人功能受限概率或干预获益预测；不能据此开始或停止药物。
