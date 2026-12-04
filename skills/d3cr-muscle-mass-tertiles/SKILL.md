---
name: d3cr-muscle-mass-tertiles
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Classifies measured D3Cr muscle mass into absolute and body-weight-relative
  tertiles using published WHI cutoffs. Use when a postmenopausal woman has a D3-creatine dilution
  muscle-mass result and asks how it compares with the study groups. Reports Chinese results and
  optional measurement scenarios.
---

# D3Cr 肌量三分位分档

使用 Banack 等 2026 年研究的表 1、附表 S1；仅限已确认绝经后的女性。
用户提供 D3Cr 稀释法检测报告上的肌量、体重、年龄、性别与绝经状态。
不要从年龄猜绝经状态，不要用 DXA 瘦体重、BIA 肌量、肌酐或尿液浓度替代。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 84 --sex female --postmenopausal yes --out out
```

CSV 表头为 `marker,value,unit`；测量键为 `d3cr_muscle_mass_kg` 和
`body_weight_kg`。单位 kg，接受 g、lb 的清单内精确换算。软件范围检查不等于诊断标准。

切点与来源已冻结在 `scripts/presets.py`，无需联网运行。不得向用户索要论文、补充表或 WHI 数据。
用户明确给出情景测量值时加 `--targets targets.csv`，格式同上，可只提供一项。
报告只显示比值与分档的算术变化，不据此设增肌、减重或用药目标。

读取 `out/report.md` 与 `out/result.json`。`out/levers.json` 包含局部比值敏感度及指定情景。
退出码 3 时先读 `out/problems.json`，向用户说明需要补测或核实哪项，不能填零或猜测。
年龄超出原样本时保留外推提示。绝对与相对分档独立，不合成总分。

每份报告以论文卡片开场，保留以下原句：

边界: 本结果仅按 WHI 高龄绝经后女性队列的界值分档，不是肌少症诊断、个人功能受限概率或干预获益预测；不能据此开始或停止药物。

验证复现的是表头明确印出的边界值与 T2/T3 映射，不是个人完整算例。
来源与差异见 [claims.md](references/claims.md)，实现合同见 [contract.md](references/contract.md)。
