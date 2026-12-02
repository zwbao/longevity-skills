# 论文、补充材料与代码核对

研究：Ward 等，2026，medRxiv，DOI 10.64898/2026.09.02.26362060，v1 于 2026-09-07 发布；预印本，未经同行评审。PubMed 42818402 标记 Preprint，Europe PMC PPR1315131 标记 preprint。原创研究，主要分析为 ADSP Release 5 病例对照比较，并非随机试验或前瞻个体风险模型。

物种：人（human / Homo sapiens），无动物或细胞实验。

样本：摘要报告 11200 病例和 19321 对照；Methods 排除不足 65 岁或必要信息缺失者，排除部分非 AD 诊断和相关个体，并将 MCI 合入 AD 组。57 个 ADSP 队列包含 ADNI，不能把 ADNI 再加一次。最终 AFR 1260 病例/2133 对照，AMR 1304/1908，EAS 1018/1271，EUR 4392/8840；合计 7974/14152（22126 人）。这些为同一比较分析集，没有独立留出的阈值验证集。

来源 GWAS（正文）：Kunkle 35274 病例/59163 对照（94437），Jansen 71880/383378（455258），Bellenguez 111326/677663（788989）。S1 的 Kunkle 行则列 21982/41944；这里保留差异，不混用为新队列计数。来源 GWAS 与 ADSP 可能部分重叠，论文另作排除可能重叠者的敏感性分析。CSA/MID 被排除，正文 CSA n=39 与 S3 的 8+37=45 也有差异，不将这些组纳入技能。

利益冲突：medRxiv 声明作者无 competing interest，正文作者声明为 None。资金来源含 NIH/NIA、ADSP/ADNI 等，未见与该阈值产品有关的专利或商业雇佣声明；不把有资助等同于商业冲突。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或相关项目的边界 |
|---|---|---|---|
| 1752 个 PRS 在个人中不一致 | S14 各相关阈值保留模型数；S15 模型标签；S16–S19 各祖源汇总统计；图 S1–S3 显示个人评分跨度 | assessFeatureCorrelation.py 相关筛选、plot_uncorrelated_features.py 绘图 | 不能拿别的 AD PRS 或一般百分位替代本文模型 |
| 优化祖源特异切点、约束至少 20% 样本在阈值以上 | S20 切点、模型、APOE 组人数和病例比例；S21 模型参数及切点 | findOptimalThreshold.py 搜索 precision 最大的切点，但当前只循环 CSA/MID，最小人数默认 10，不是正文最终四组/20% 完整实现 | GenoPred 是上游评分流程，不是这里的固定阈值对照 |
| 高低 PRS 组在 APOE 层内的 AD 比例不同 | S20 的病例对照条件比例，不是前瞻个体绝对风险 | plot_feature.py 当前硬编码另一个 Kunkle sparse 列，且只画部分 APOE 组 | 不能声称该脚本原样复现最终图 5 |
| EUR 阈值前后斜率不一样 | S22 各祖源 OR、交互、LRT；没有个体预测所需全部截距和协变量系数 | 仓库未见完整最终交互回归预测实现 | 不据 OR 或图点拟合个人患病概率 |
| 同方法及标准化才可互比 | S20–S21 有可直接使用的四个查表切点 | GenoPred 配置含本地 GWAS/VCF 路径，原始数据未提交；没有固定上游软件版本及完整标准化输出成品 | 不以当前 GenoPred 默认设置冒充作者原运行 |

数据访问说明：ADSP 经 NIAGADS 受控访问；未取受控数据。公开代码已克隆并检查，快照 commit `300f30f89dd64b33639eeb7c385b510a92098db8`，GPL-3.0。新脚本是阈值查表实现，没有复制上游分析代码。

## 全部补充材料清单与列核对

已打开 Supplementary Tables Excel 的 22 个工作表并解析全部有值行；没有把未下载的文件当作空表。

| 表 | 已核对的内容/列 |
|---|---|
| S1 | Study, Year, # Cases, # Controls, Population, AD Diagnosis |
| S2 | Sample ID discrepancies，VCF/phenotypic ID 不一致和排除说明 |
| S3 | 排除祖源：Ancestry, N (Cases/Controls), Age, Female %, APOE ε4 Carriers % |
| S4 | Population, Total Cases/Controls, ADGC Cases/Controls, WES Cases/Controls |
| S5 | ADGC Cohorts 名单 |
| S6–S8 | AMR/AFR/EUR：PRS, group1, group2, u_statistic, p_value, n1, n2 |
| S9–S11 | AMR/AFR/EUR：PRS, group1, group2, ks_statistic, p_value |
| S12–S13 | EUR 去 ADGC/去 WES：PRS Algorithm；病例/对照的总体、年龄、性别、APOE 平均 PRS±SD；Mann–Whitney U p-value |
| S14 | Population, Spearman's rho threshold, Number of unique PRS |
| S15 | Figure Label, GWAS Source, Algorithm, Hyperparameters；有跨列冲突，见 contract.md |
| S16–S19 | EUR/AMR/EAS/AFR：病例/对照总体、年龄、性别、APOE 的 PRS 均值±SD及 MannU；S16 另有 Most precise threshold、人数和 Percent accuracy（与 S20 选择约束不混用） |
| S20 | Genetic_Ancestry, Best_Feature, Optimal Threshold, P-value；Exp/Obs_AD/controls_above、Total_above；APOE 各组人数和 Prop_AD 的 above/below；Total_below |
| S21 | Genetic Ancestry, GWAS Source, Algorithm, Hyperparameters, PRS Threshold |
| S22 | Genetic Ancestry, PRS OR Below/Above Threshold, Interaction OR, Interaction p-value, LRT χ²(1), LRT p-value |

Supplementary Figures PDF 共 5 页：标题、目录、S1（按 GWAS 的个人最大 PRS 跨度）、S2（按算法）、S3（最小跨度）。这些图没有给出可从基因型直接重跑的个人评分输入，也没有提供一套新的 SNP 权重表。本文没有另外发布 Appendix/eMethods 数据文件链接；两个补件已全部取得。

## 来源与文件核验

- [medRxiv 全文](https://www.medrxiv.org/content/10.64898/2026.09.02.26362060v1.full)：直连受限后经 Jina 公开文本层读取，另由 Europe PMC 全文 XML 核对。
- [medRxiv 补件目录](https://www.medrxiv.org/content/10.64898/2026.09.02.26362060v1.supplementary-material)：列出 `362060_file02.pdf` 和 `362060_file03.xlsx`。
- [Supplementary Tables 原链接](https://www.medrxiv.org/content/medrxiv/early/2026/09/07/2026.09.02.26362060/DC2/embed/media-2.xlsx?download=true)。
- [Supplementary Figures 原链接](https://www.medrxiv.org/content/medrxiv/early/2026/09/07/2026.09.02.26362060/DC1/embed/media-1.pdf?download=true)。
- [Europe PMC 补件下载](https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1315131/supplementaryFiles)：实际取得 Excel/PDF 的公开镜像，包内还含正文图。Excel SHA-256 `e1fe7c97def41d70816ec249437906932041dbfd0d267043a3f1d3ef297abaf2`；PDF SHA-256 `33dd51c18f7bccbb242fde38a81f92934920b83dddeb4cc9592a84020b51d95a`。
- [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1315131/fullTextXML)。
- [PMC13622712](https://pmc.ncbi.nlm.nih.gov/articles/PMC13622712/) 实际仅有摘要，并声明许可不允许存档全文；没有将其视作已读全文。
- OpenAlex W7211963702 的 locations 指向 medRxiv、PMC、PubMed，无额外作者接收稿来源。
- [作者代码](https://github.com/jmillerlab/prs_comparisons)及 [GenoPred 上游文档](https://opain.github.io/GenoPred/pipeline_readme.html)；核查后不套用更新后的软件默认标准化。

`data/thresholds.json` 只转录 S21 的事实模型定义和四个阈值，以 S20 交叉核对。源材料标注 CC-BY-NC 4.0，保留作者、DOI、源链接及许可说明；不把全文或原补件复制到仓库。
