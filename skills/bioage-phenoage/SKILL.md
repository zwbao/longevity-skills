---
name: bioage-phenoage
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the BioAge nine-biomarker PhenoAge benchmark and its difference from
  chronological age using the author's log1p CRP preprocessing. Use for a personal BioAge phenoage0
  readout from blood chemistry and blood counts, or to evaluate user-supplied biomarker target
  scenarios. Requires all nine measurements and age; reports in Chinese with units, provenance and
  model limitations.
---

# BioAge 九项血检表型年龄

按 Kwon 与 Belsky，GeroScience 43:2795–2808（2021），计算作者发布数据中的 `phenoage0` 基准版。

用户命令：

> 用我的九项血检和实足年龄计算 BioAge 表型年龄；如提供目标表，再算目标情景。

需要同一次采血的白蛋白、肌酐、葡萄糖、C 反应蛋白、淋巴细胞百分比、MCV、RDW-CV、碱性磷酸酶、白细胞计数，以及采血时年龄。原始浓度必须保留单位；不得把淋巴细胞绝对数当百分比，或把 RDW-SD 当 RDW-CV。作者 NHANES III 基准数据筛选了空腹至少 8 小时者；记录用户采血条件，不能把非空腹测量声称为同条件验证结果。

从技能目录运行：

```bash
python3 scripts/personal_report.py --biomarkers blood.csv --age 48 --out out
```

CSV 表头为 `marker,value,unit`，键、别名、单位换算和录入范围以 `skill.json` 为准。年龄接受 20–90 岁；超过原作者 NHANES III 基准子集的 84 岁上限时，报告注明外推。`--sex` 可选，仅接受上下文，不影响公式。无需联网即可执行。

用户主动提供目标时增加 `--targets targets.csv`；格式同血检表，可以只填部分血检目标。年龄不能作为目标；不自动生成健康目标。始终输出 `out/levers.json`，含当前敏感度；有目标时再写单项与共同目标的模型变化。

成功输出 `out/report.md`、`out/result.json`、`out/levers.json`。缺项、单位错误、非数值或超出录入范围时退出 3，写 `out/problems.json` 和说明报告，不保留上次的计算结果。不估填缺项、不把 `<检出限` 当作实际测量值。

参数已在技能内冻结。禁止让用户寻找 NHANES、CALERIE 个体数据、论文、补表、R 模型对象或 GitHub 文件。本技能不要求用户安装 R。

使用范围：固定九项基准版，CRP 先转为 mg/dL 再取 `log(1+CRP)`；不能混用 `log(CRP)` 版本。不支持自选指标重新训练、KDM、HD 或 CALERIE Original/V1/V2 版本。它与仓库的 `accelerated-biological-aging-risk` 在 BioAge log1p 模式上有重叠，本技能只提供这个固定版本；不要把两者当独立时钟或独立验证证据。八项无 CRP 重拟合版是另一个模型。

个人报告必须以论文卡片开头，注明尚未复现论文印出的个人算例。六条作者发布数据的回归检查不能称作论文算例复现。保留边界原句：

> 边界: 这是血检模型读数，不是衰老速度、诊断或个人寿命预测；目标情景不代表干预效果，不能据此开始、停止或调整药物。

参数来源、科学范围与材料核查见 [references/contract.md](references/contract.md)、[references/claims.md](references/claims.md) 和 [references/sources.md](references/sources.md)。
