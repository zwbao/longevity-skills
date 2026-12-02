---
name: ancestry-specific-extreme-prs
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares an individual's previously computed Alzheimer's polygenic score with the
  ancestry-specific extreme threshold printed by Ward et al. (2026). Use for interpreting an existing
  PRS with documented matching GWAS, algorithm, hyperparameters, genetic ancestry, and reference
  standardization. Reports threshold membership in Chinese, without estimating disease probability.
---

# 祖源特定极端 PRS 阈值对照

适用于已有可靠来源 PRS 的人。先核对原评分报告中的模型和参考标准化，
不能从“阿尔茨海默病 PRS”“z-score”字样推断兼容性，不能为了运行而改名。
来源不明时说明缺少评分口径，请向评分提供方核实；不要索要论文、补表或公共参考数据。
不接收 VCF、原始基因型、百分位、自行队列标准化分数或仅 APOE 分型。

## 用户命令

```bash
python3 scripts/personal_report.py --measurements my-prs.csv --age 72 --ancestry EAS --model kunkle-2019-lassosum-s1-lambda0.00264 --standardization paper-reference --out out
```

CSV 表头 `item,value,unit`；测量键 `prs_z`，单位 `1`（无量纲）。
缺项、单位错误、超范围或来源标识不符时退出 3，生成 `out/problems.json`，
不产生分类结果。有效输入生成中文 `out/report.md` 和 `out/result.json`。

## 模型与口径

四个本地模型标识逐项对应正文表 3，不是公共 PGS 编号：

| 遗传祖源 | 模型标识 |
|---|---|
| AMR | `bellenguez-2022-ldpred2-nonsparse-p0.018-h2-0.05` |
| AFR | `bellenguez-2022-lassosum-s0.9-lambda0.00162` |
| EAS | `kunkle-2019-lassosum-s1-lambda0.00264` |
| EUR | `kunkle-2019-lassosum-s0.9-lambda0.00264` |

祖源须来自遗传推断，不能用国籍或自报族裔替代。
`paper-reference` 表示已从评分来源确认与论文的 GenoPred 参考标准化一致，
不是把任意 PRS 转成相同尺度的选项。不同软件版本、参考人群和变异集的分数不能默认为等价。
程序只检查提供的标识；原评分来源仍是必要证据。

年龄只检查适用范围，不调整阈值。PRS 是固定遗传输入，不接受目标值，不生成生活方式杠杆。
只有四个单评分阈值进入个人报告；不组合 APOE 或 JRip 规则。
报告应解释“低于阈值”不等于低风险，“达到阈值”不等于患病。

## 每份报告必须保留

论文卡片、预印本状态、同口径输入限制和以下边界句原样保留：

> 预印本，未经同行评审；仅对照论文模型及同一参考标准化口径下的 PRS 阈值，不是阿尔茨海默病诊断、个人患病概率或未来发病预测。未达到阈值不能解释为低风险；达到阈值也不等于已经患病或必然发病。不能据此开始、停止或调整任何药物。

来源核查见 `references/claims.md`，计算范围及复现证据见 `references/contract.md`。
