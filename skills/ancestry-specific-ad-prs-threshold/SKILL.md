---
name: ancestry-specific-ad-prs-threshold
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares an existing Alzheimer's disease PRS with its published ancestry-specific
  threshold after checking model and score provenance. Use for a person with a reference-standardized
  PRS from the matching S21 model who asks which side of the study cutoff it falls on. Requires
  documented genetic ancestry and matching scoring and standardization; does not calculate PRS from
  variants or predict individual disease probability.
---

# 祖源特异的 AD PRS 阈值对照

用户命令：

> 请用我的标准化阿尔茨海默病多基因评分、计算来源说明和年龄，按匹配祖源及模型的研究阈值分档。

使用 Ward 等 2026 年 medRxiv 预印本的补表 S20–S21。预印本，未经同行评审。

## 输入与选择

- 个人测量 CSV，表头 `marker,value,unit`，一行 `prs_z_score`，单位 `score`。
- 测量时年龄 `--age`，至少 65 岁；性别 `--sex` 可选，不改变结果。
- `--provenance` 指向原计算报告整理成的 JSON，字段见下。只能依据真实来源整理，不能为通过校验自动补入“已确认”。

遗传祖源来自基因数据推断，不能按国籍、民族、自报种族选择，也不能按结果高低挑模型。仅接受：

| ancestry | model_id | gwas | algorithm | hyperparameters |
|---|---|---|---|---|
| AFR | prs11 | Bellenguez et al., 2022 | MegaPRS | `{"ldak_model":179}` |
| AMR | prs12 | Kunkle et al., 2019 | Lassosum | `{"s":1,"lambda":0.003360}` |
| EAS | prs13 | Jansen et al., 2019 | DBSLMM | `{"heritability_factor":1.2}` |
| EUR | prs14 | Kunkle et al., 2019 | LDpred2 no sparse | `{"p":0.056,"h2":0.07}` |

上述五个字段都必须在来源 JSON 中出现，并彼此一致。还必须有：

- `score_scale`: `"paper_reference_standardized"`，明确这是原研究所用标度。
- `matches_paper_processing`: JSON 布尔值 `true`，须有原计算方对评分权重、预处理、参考标准化一致性的核实依据。
- `source_note`: 非空文本，注明原计算报告或处理记录及核实依据。这里不需要身份证号等身份信息。

这些声明不能由“使用 GenoPred”一句推导出来。当前软件默认标准化可能与原研究不同；论文没有提供可直接加载的完整标准化成品。原始 PRS、队列内 z 分数、百分位、不同 GWAS/超参数分数都不能代入，也不能用一般人群均值和标准差换算。无法确认时停止，请用户向原计算方取得**自己的评分计算说明**；不要索要公共补表、ADSP 原始队列、GWAS 或软件源码。

AMR 使用 S20、S21 的 λ；正文写法不同。EUR 采用 S20、S21 相互一致的 LDpred2 定义，未采用 S15 的冲突参数列。来源冲突和本工具范围见 [合同](references/contract.md)。

## 运行

由 agent 执行 `scripts/personal_report.py`，传入 `--measurements`、`--provenance`、`--age`、`--out`。运行只依赖 Python 标准库，无需联网。方法常数已冻在 `data/thresholds.json`；不得让用户自行下载公共材料。

成功写出 `out/report.md` 和 `out/result.json`。缺项、单位错误、超范围、模型不符或来源未确认，退出码为 3，写出 `out/problems.json`，所有结果置空。将具体缺项转述给用户，不猜测数值或来源。

报告使用中国读者可理解的中文，先放论文卡片，再放个人结果。输出仅为低于或达到/超过研究阈值；等号归入上组。不要给出高/中/低临床风险等级、个人患病百分比、未来发病年龄或终生风险。

遗传分数不是可调整目标，因此没有 `--targets` 或 `levers.json`。年龄、性别及现用药不会改变切点；不按生活方式或用药修改分组。

每份报告保留原句：

> 边界: 预印本，未经同行评审；本结果仅将同模型、同参考标准化的个人 PRS 与研究切点对照，不代表个人患病概率、诊断、排除诊断或未来发病预测，不能据此开始或停止药物。

验证保留 draft：测试复现的是补表阈值查表和图 6 的等号归组规则，没有重跑原研究基因型评分、队列优化或临床验证。
