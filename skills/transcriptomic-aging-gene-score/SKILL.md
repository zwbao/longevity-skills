---
name: transcriptomic-aging-gene-score
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates raw Transcriptomic Aging Gene Scores (TAGS) from a person's normalized
  whole-blood RNA expression using the published Horvath, Hannum, PhenoAge, GrimAge and DunedinPACE
  gene weights. Use for TAGS、转录组衰老评分 or RNA expression aging scores. Requires complete selected gene
  panels and confirmed edgeR TMM log2CPM preprocessing; reports raw scores in Chinese without
  age-acceleration or clinical-risk interpretation.
---

# TAGS 转录组衰老评分

接收一个人的全血 RNA 测序表达，按 Arpawong 等，npj Aging，2026 的式（1）计算原始 TAGS。数据类型为 transcriptomics（专门的组学检测），不是常规血液化验或甲基化数据。完整产品合同见 [references/contract.md](references/contract.md)。

```bash
python3 scripts/personal_report.py --measurements /path/to/expression.csv --normalization edger-tmm-log2cpm-prior2 --clock all --out out
```

输入 CSV 为 `marker,value,unit`。每行一个基因；名称接受无版本 ENSG、发布表中对应的带版本 ENSG，或没有歧义的基因符号。`value` 是已经完成作者流程的 log2CPM；`unit` 填 `1`（无量纲），包括使用规范键名时也必须填。不得把计数、CPM、TPM、FPKM、z 分数简单改写单位后提交。

预处理必须是全转录组矩阵上的 edgeR `DGEList`、`calcNormFactors`（默认 TMM）、`cpm(log=TRUE, prior.count=2)`。先归一化再提取所需基因；不能在缩减后的基因面板上重算库大小，不能再次取对数。只有确认个人文件的处理流程后才传 `--normalization`。若只有原始计数，需要先由测序分析流程产生此表达矩阵，本技能不执行或声称验证了计数预处理。

`--clock` 可选 `all`（默认）、`Horvath`、`Hannum`、`PhenoAge`、`GrimAge`、`DunedinPACE`。分别需要 52、155、470、730、3443 个 ENSG；全部模型的并集为 3750 个。选择哪些模型就必须交齐哪些模型的基因。其他基因行不计分；任一必需基因缺失、单位错误或数值不合法，退出 3 并写 `out/problems.json`，不填均值或零、不缩短分母。

`--age`、`--sex` 可省略，只作背景。`--targets` 可选，使用相同表头，只含所选模型中希望替换的基因。输出 `out/levers.json` 的每项敏感度、单项变化及所有目标同时代入的分数，仅为固定其他输入的代数情景，不是可执行的健康目标或干预效果。

权重已冻在 `data/`，不向用户索取补充表、作者代码、GEO、HRS 或参考队列。来源、逐表核查和计算差异见 [references/claims.md](references/claims.md) 和 [references/sources.md](references/sources.md)。

报告输出 `out/report.md`、`out/result.json`、`out/levers.json`。每份报告（包括输入失败）从论文卡片开始，并写明“仍在验证”。没有个人印出示例，不能把软件算术检查或基因计数核对说成已复现论文得分。只解释原始分数；不输出残差、z 分数、年龄、百分位、风险或正常/异常分档。

每份报告保留以下边界：

> TAGS 原始分数是研究用的基因表达加权平均，不是生物年龄、衰老速度或个人患病及死亡风险；未经年龄和细胞组成校正，正负号不能判定衰老加速或减速。不能据此开始、停止或调整药物。
