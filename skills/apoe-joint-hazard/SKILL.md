---
name: apoe-joint-hazard
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Uses confirmed APOE ε4 allele counts and supported genetic ancestry to calculate a
  dementia hazard ratio from a joint longitudinal-hazard model. Triggers when a person asks how their
  APOE genotype relates to dementia risk. Produces a Chinese report with a zero-ε4 reference,
  population limits, and the preprint caveat.
---

# APOE ε4 联合纵向危险模型

用户命令：**“用我的 APOE ε4 个数和已确认的遗传祖源，算这项研究中的痴呆相对危险比。”**

该方法来自 Clapp Sullivan 等，medRxiv，2026；预印本，未经同行评审。

## 输入与适用范围

需要已确认的 APOE ε4 等位基因个数（整数 0、1、2）、年龄，以及来自可信遗传资料的祖源分组。
只支持 HRS 的 EUR、AFR、AMR 三组；不能按姓名、语言、国籍或居住地替人选择。
未知、东亚或其他未研究祖源时停止并说明缺口。适用于年龄大于 50 岁、基线无轻度认知障碍或痴呆的研究情境。
已有认知障碍或痴呆者不使用本技能预测病程。年龄上限 120 仅用于发现输入错误，不代表已在该年龄验证。

数据类型为个人遗传检测结果，不是常规血液化验。
CSV 表头为 `marker,value,unit`；规范行例如 `apoe_e4_count,1,1`。
只接收已经确认的 ε4 个数，不自行从未定相原始 SNP 推断分型；不能把“ε4阳性”自动当作一个等位基因。
单位 `1` 表示个数的无量纲编码，不接受百分比或浓度换算。

## 执行

```bash
python3 scripts/personal_report.py --measurements /path/to/apoe.csv --ancestry EUR --age 70 --out out
```

祖源按已确认资料选择 `EUR`（欧洲相似）、`AFR`（非洲相似）、`AMR`（美洲混合）。
`--sex` 可选；年龄与性别不进入本次相同协变量条件下的剂量对比公式。
缺项、错单位、非整数、无效年龄或不支持的祖源均退出 3，并写 `out/problems.json` 和带论文卡片的中文问题报告。
成功写 `out/result.json` 和 `out/report.md`。

技能已冻结所需系数，不向用户索要补充表、GWAS 数据、认知队列、论文 PDF 或研究代码。
无需联网即可运行。三个祖源的参数分开使用，不混合、不外推。
APOE 个数不可修改，本技能没有可设定的健康目标，因此不提供 `--targets` 或 `levers.json`。

## 解释约束

只输出相对于同祖源、协变量相同且零个 ε4 者的模型总效应危险比及其自然对数。
零拷贝的参考值不表示没有痴呆风险；不能称为“相对于普通人”的风险，也不能转成百分比患病概率。
两个拷贝的结果是线性对数危险假设下的剂量外推；原文未单独验证双拷贝分档。
不输出发病年龄、寿命、认知轨迹、干预效果或多基因评分，不提出用药剂量或启停建议。
AMR 总效应未显著，不能据接近参考值得出“没有关联”。

每份报告由 `paper_card.py` 放置论文卡片，并保留以下原文边界：

> 预印本，未经同行评审；结果是观察性队列的 APOE ε4 剂量关联危险比，不是个人患病概率、诊断或因果效应，不预测发病年龄、寿命或治疗收益。未在东亚祖源人群验证，不能据此开始、停用或调整药物。

出处和复现范围见 [references/contract.md](references/contract.md)、[references/claims.md](references/claims.md) 与 [references/sources.md](references/sources.md)。
