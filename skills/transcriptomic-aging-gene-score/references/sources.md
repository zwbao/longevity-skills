# 来源审计（2026-12-03）

全文从 [npj Aging期刊页面](https://www.nature.com/articles/s41514-026-00446-x) 获取并读取；无本地订阅缓存。原始下载仅保留在临时目录，不将全文或补充原文件复制进仓库。期刊列出的四个补充附件全部成功下载并打开。论文卡片和 skill.json 保留全部附件的直接URL。

| 文件与工作表 | 核查到的列/内容 | 评分用途 |
| --- | --- | --- |
| 41514_2026_446_MOESM1_ESM.pdf | Supplementary Information：S1–S3附件索引；S4表型描述；S5关联Estimate/Std.Error/p-value/95%CI；S6性能；S7诊断；S8 CpG映射；S9 CpG–基因相关；图S1–S8 | 未找到个人表达向量与TAGS输出示例、残差回归常数或z标准化常数 |
| 41514_2026_446_MOESM2_ESM.xlsx，S1a.Horvath至S1e.DunedinPACE | Ensemble Name, base mean, coefficient (log2), coefficient (natural), pvalue, qval, FDR-adjustedP, Gene Symbol | 权重与ENSG列表齐全 |
| 同一工作簿，S1f.Gene Overlap | Gene, # of overlaps, Horvath, Hannum, PhenoAge, GrimAge, DunedinPACE | 按基因符号的交集；不是个体输入输出 |
| 41514_2026_446_MOESM3_ESM.xlsx，S2a–e | Gene Set, Description, Size, Leading Edge Number, ES, NES, P Value, FDR | GSEA结果，无个人分数 |
| 41514_2026_446_MOESM4_ESM.xlsx，S3a.GO_75clusters | GO.cluster, IC, GO.ID, term, definition；各clock的genes_frequency/pvalue/-log10_pvalue/Significant_genes/Significant_genes_symbol | GO聚类，无评分常数 |
| 同一工作簿，S3b.GO_4themes | Group, GO.ID, GO.name, value, cluster, IC, GO.ID, term, definition | GO主题，无个人分数 |

作者账号的公开仓库中定位到 [em-arpy/TAGS](https://github.com/em-arpy/TAGS)，已克隆，固定提交 `88afb16b57dff5f871240f39afa165ea1afefdd3`。打开了 README.md、Calculate_TAGS_5clocks_July2026.R、LICENSE 及 gene_lists/ 的全部五个CSV（另有gitignore.txt，无数据）。五个CSV列为 `geneID,geneID2,base_mean,coeff_log2,coeff_natural,pvalue,qval,FDR,gene_symbol`。CSV文件以原字节冻结在本技能data/，保留MIT许可证与逐文件SHA-256（skill.json）。计算复用这些权重，没有复制完整作者R程序或训练数据。

核查 [Europe PMC记录](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1038/s41514-026-00446-x&format=json) 的作者、年份、出版类型；这是同行评议期刊文章。发表日期2026-07-20，npj Aging卷12，文章152。

另已打开 GEO 原始系列元数据：[GSE165083](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165083)、[GSE224624](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE224624)、[GSE251786](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251786)。它们是既往疾病研究的原始组学数据；各元数据列有大型RAW.tar附件。本技能不使用这些队列作计算输入，未下载这些大型原始档案，未声称复跑外部验证。本文 Data availability 说明基于GEO生成的变量需向通讯作者合理请求，公开TAGS仓库没有这些派生得分。

HRS资料按论文Data availability追踪到 [公共数据](https://hrs.isr.umich.edu/data-products)、[敏感健康数据](https://hrsdata.isr.umich.edu/data-products/sensitive-health)、[遗传数据](https://hrs.isr.umich.edu/data-products/genetic-data) 及 [NIAGADS申请说明](https://niagads.scrollhelp.site/support/application-instructions)。本次访问三个HRS页面均返回HTTP 403，不能声称已读其网页；NIAGADS说明和期刊表1页面成功获取。论文明确个体HRS数据受数据使用协议限制，需要申请批准；未申请、未下载受限个体数据，也没有把“受限”表述为“数据不存在”。这些数据不作为运行原始式1的依赖。
