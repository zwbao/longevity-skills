# 材料核查记录

核查日期：2026-12-03。未提供本地订阅缓存目录；全部从公开一手来源获取，原始全文和PDF留在临时目录，没有复制入仓库。

## 全文与补充文件

- [期刊HTML全文](https://www.nature.com/articles/s41514-026-00434-1)：已读Introduction、Results、Discussion、Methods、Data availability、Acknowledgements和Competing interests，检查补充文件与代码链接。
- [期刊PDF](https://www.nature.com/articles/s41514-026-00434-1.pdf)：已打开并提取全文，核查正文Tables 1–7；Fig. 8另作图像检查，确认10名甲基化对照。
- [Supplementary information](https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00434-1/MediaObjects/41514_2026_434_MOESM1_ESM.pdf)：期刊只列这一个补充文件，已下载、读取全部22页，并视觉核对第9页补表6和第18页补图2。下载内容SHA256：`e5dec58343b84cc16f6ede4d464c51e13e7588e70338e9e1c91d3236c0f32eee`。
- 正文Table 7的独立HTML页曾返回访问错误，已用同一论文的完整PDF第8页读到表格，未把访问失败当作没有数据。
- 本文未链接GitHub、Zenodo或OSF研究仓库。Data availability说明个体遗传/甲基化数据不公开存储，没有可下载的个体示例。

## 补充文件逐项记录

| 部分 | 页码 | 已核对内容/列名 | 与本计算的关系 |
| --- | --- | --- | --- |
| Supplementary Methods | 2 | Genotype imputation and polygenic risk score analysis；HRC、GRCh37、QC、PLINK2、z-score | 为另外两套PRS流程，不是EAC权重 |
| Table 1 | 3 | Variables、B、R、t、p；基线LTL回归 | 不参与 |
| Table 2 | 4–5 | Variables、b、r、t、P-Value；随访LTL/DNAmAge/AgeAcc | 不参与 |
| Table 3 | 6 | Variables、b、r、t、P-Value；纵向变化 | 不参与 |
| Table 4 | 7 | Mean ± SD、Paired t-test；DNAmAge与年龄 | 不是EAC个体示例 |
| Table 5 | 8 | Mean ± SD、P value；AgeAcc | 不参与 |
| Table 6 | 9 | rsID、Risk allele、Non-effect allele、Reference | 17行完整冻结到presets.py；Reference为引文编号 |
| Table 7 | 10 | rsID、Gene、Risk allele、Effect allele frequency (Worldwide)/(EUR)/(48 Italian IPF) | 人群频率，不可替代个人输入 |
| Table 8 | 11 | Parameter、PGS005323 (Zhu et al.)、PGS004695 (Wang et al.) | 外部加权模型与本EAC不同 |
| Table 9 | 12 | Metric、PGS005323、PGS004695 | 病例对照性能，不是个人概率 |
| Table 10 | 13 | rsID、Gene / Locus、Previously identified in this study | 22位点列表，无个体输入；表题误引Supplementary Table 4 |
| Table 11 | 14 | IPF Patients、Controls；人数、年龄、性别、LTL | 101病例/23对照 |
| Table 12 | 15–16 | SNP、Gene、Locus、Annotation、Reference | 44位点初选表，不能全部加入最终EAC |
| Figure 1 | 17 | T0/T1时钟与年龄散点、相关系数 | 无EAC输入 |
| Figure 2 | 18 | 48个体EA总数；图注范围10–22、均值16 | 未给对应17位点基因型，不能复现个人总分 |
| Figure 3 | 19 | PGS004695分布与ROC | 无EAC输入 |
| References | 20 | 补充文献1–10 | 补表6Reference列所指引文 |
| STROBE checklist | 21–22 | Item No、Recommendation、Page No | 无新参数或个人示例 |

## 外部公开评分数据

两套PRS已分别打开Catalog页面和压缩评分文件，读取完整文件并核对数据行数/表头；文件不纳入本技能，也不把其参数混入EAC。

- [PGS005323页面](https://www.pgscatalog.org/score/PGS005323/)及[原始评分文件](https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS005323/ScoringFiles/PGS005323.txt.gz)：653482行，列为rsID、chr_name、chr_position、effect_allele、other_allele、effect_weight；原始构建GRCh37。原始全量模型公开不等于本文605362位点版本及其z-score参考常数公开。
- [PGS004695页面](https://www.pgscatalog.org/score/PGS004695/)及[原始评分文件](https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004695/ScoringFiles/PGS004695.txt.gz)：23行，上述列外还有allelefrequency_effect、locus_name、OR；原始构建标NR。本文补表10排除rs537322302后用22位点。

最终EAC不需要外部PRS权重或任何未公开队列参数。运行时不联网。
