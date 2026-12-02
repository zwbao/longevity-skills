# 来源与主张审计

Ward 等，2026，medRxiv，DOI **10.64898/2026.09.08.26362504**，2026-09-09 v1。
预印本，未经同行评审。核查日期：2026-12-03。

研究设计：ADSP Release 5 中的回顾性遗传病例对照分析，在同一数据中选择极端阈值并评估富集，
没有独立前瞻性验证。MCI 与 AD 合并为病例标签。
物种：人（human，Homo sapiens）；没有本研究动物或细胞实验。
利益冲突：作者首页明确 `Author Disclosures: None`。大量 ADSP/ADNI 队列资助在致谢逐项列出，
包括 NIH/NIA 等及 ADNI 的公共、慈善和企业合作资助；“作者无披露”不等于没有研究资助。

## 全部样本与层次

- 正文样本选择段与摘要：11,200病例、19,321对照，合计30,521；末次接触年龄≥65。
- 实际四祖源分析（正文 Cohort Composition/Table 2）：AMR 1,304/1,908；
  AFR 1,260/2,133；EAS 1,018/1,271；EUR 4,392/8,840（病例/对照）。
  四组合计8,474病例、14,152对照，共22,626。保留与上一个筛选阶段的差别，不说四组共有30,521人。
- CSA 39、MID 9因样本少排除；自报 Native Hawaiian/Pacific Islander 11及 American Indian/Alaska Native 78亦排除。
- ADNI 是 ADSP 内来源队列的一部分，不是另加一个独立验证样本。
- 三份上游 GWAS（Table 1）：Kunkle 2019 为35,274病例/59,163对照；
  Jansen 2019 为71,880/383,378；Bellenguez 2022 为111,326/677,663。
  主要为欧洲祖源，后两者包括 proxy 病例。它们不是本研究的独立外部验证样本。
- Table 3 极端层：AMR 11/1、AFR 12/0、EAS 12/1、EUR 42/0。
  这些是选择后的病例/对照计数，不能把零对照解释为个人百分之百发病。
- 作者讨论潜在 GWAS/ADSP 重叠；重叠排除分析不能代替独立前瞻性验证。

## 逐项对应

| 论文声称什么 | 补充表里实际有什么 | 公开代码实际算什么 | 同名或相关方法的区别 |
|---|---|---|---|
| Table 3 四个祖源的最优极端 PRS 阈值 | 工作簿未给新的表3单评分权重；给样本筛选与 JRip 条件 | `findOptimalThreshold.py` 扫描已有 PRS，使用 ≥，要求至少10人；输出阈值、病例/对照数与百分比 | 本技能仅比较已有同口径 PRS，不优化阈值 |
| PRS 由 GenoPred、三GWAS、九算法产生 | 无可用于从原始基因型重算表3全部模型的最终SNP权重及标准化成品 | 作者配置指向本地GWAS和受控VCF；GenoPred是通用评分流水线 | 通用 GenoPred 当前默认版本不等于论文冻结环境；任意AD PRS不能互换 |
| APOE-independent 极端层及 JRip 组合富集 | 含APOE与不含APOE的顺序规则、病例/对照计数、百分比、基线与检验 | 作者仓库公开了相关筛选、阈值与绘图代码，未见本次补表完整JRip成品执行器 | 表3阈值与JRip组合规则是不同分析；本技能不实现后者 |
| 个别对照者也有极端PRS | 表3 AMR/EAS各一个对照与正文叙述相符 | 不需要队列数据即可核对正文给出的两个分数与阈值的比较 | 阈值分类不是临床AD分类 |

## 已打开的材料及文件出处

无本机订阅缓存。DOI与 medRxiv 页面通过网页工具/静态获取受访问限制；
实际全文来自 [PMC13622773 HTML](https://pmc.ncbi.nlm.nih.gov/articles/PMC13622773/)，
已读方法、表1–3、结果、讨论、图注、披露、致谢、数据可用性及参考文献。
[medRxiv 原文入口](https://www.medrxiv.org/content/10.64898/2026.09.08.26362504v1.full)
及其 supplementary-material 页面均尝试过。浏览器依赖检查的代理连接超时，随后通过公开静态来源取得材料。

PMC 页面只列出一份 Supplement 1：
[media-1.xlsx](https://pmc.ncbi.nlm.nih.gov/articles/instance/13622773/bin/media-1.xlsx)，59.6KB。
直接下载返回浏览器下载挑战页；实际文件来自
[Europe PMC supplementaryFiles](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622773/supplementaryFiles)。
该ZIP网络流超时，但已完整传输的 `media-1.xlsx` 条目可以完整解压，
工作簿自身ZIP所有条目的CRC检查通过，文件61,030字节，SHA256
`d76ec3ccf04a4e71107a397769bd1a08b19189a1deacd15dff4e75b9ca87ef22`。
没有声称下载包后续未完整传输的图像已取全；论文图注已从全文读取。
三个工作表全部打开，列名与内容如下：

| 工作表原名 | 内容与列名 |
|---|---|
| `Table S1 ADSP Sample Selection` | S1.1：Release Notes Update / ID in VCF / ID in Phenotype File；21项ID对照。S1.2：IDs not found in Phenotype Files；4项排除ID。 |
| `Tables S2-S5 JRip with APOE` | Rule Number / Rule / Number of Cases / Number of Controls / Percent Cases / Odds Ratio compared to Baseline / Expected Number of Cases / Expected Number of Controls / P-value / Total Baseline Cases and Controls（部分段为Total Cases and Controls）/ Baseline Cases / Baseline Controls / Baseline Percent Cases / Note。包含EUR、AFR、AMR、EAS及额外重叠排除分析。 |
| `Tables S6-S9 JRip no APOE` | 同类规则、病例/对照、百分比、基线、检验和Note列，四祖源分别列出。 |

补表明确按顺序执行规则，命中多个只计第一个。工作表名称S2–S5/S6–S9与内部标题
“Supplementary Table 1–8”不一致；含APOE页A64保留编辑批注 `REMOVE THESE??`，
EAS规则有 `MegaPRS--JKunkle`，无APOE EUR规则有 `s=1l` 等拼写问题。
不自行纠正这些条件后宣称完整复现JRip。列名“Odds Ratio”也不在个人报告中转换成个人风险。

额外尝试 [BioStudies S-EPMC13622773](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC13622773)
及其 `media-1.xlsx` 下载：索引列出1,567,707字节，实际取得工作表为 `FindAllMarkers`、`key`，
与本文和PMC文件不一致，故排除该副本，绝不用它作为本文补表。
没有把原文、缓存或整份下载文件复制进仓库；只保存计算常数与审计说明。

## 代码与数据

本文方法引用的前序研究 *Alzheimer’s Polygenic Risk Scores Are Not Interchangeable: Evidence from 1,752 Models*
（10.64898/2026.09.02.26362060）给出
[jmillerlab/prs_comparisons](https://github.com/jmillerlab/prs_comparisons)。
已克隆并核查 README、GenoPred 配置、GWAS列表、评分合并及阈值脚本，commit
`300f30f89dd64b33639eeb7c385b510a92098db8`。
README确认阈值为≥；该提交的阈值脚本实际循环CSA/MID，不能称为开箱即复现四祖源分析。
仓库没有提交个人级PRS或完整已训练表3模型；这不否认正文已经印出阈值。

已克隆 [opain/GenoPred](https://github.com/opain/GenoPred)，commit
`278467b944dc9a119d574c8b730cb76e8775627f`，核查 `functions/pgs.R` 的参考均值/SD缩放、
配置与评分算法文件；也读了官方
[technical details](https://opain.github.io/GenoPred/pipeline_technical.html) 和
[instructions](https://opain.github.io/GenoPred/pipeline_readme.html)。
公开参考基因型资源 [Zenodo 10640523](https://zenodo.org/records/10640523) 页面已打开，
它是通用1KG+HGDP基因型参考，507.1MB压缩包未下载，不是本文四模型的最终权重或标准化成品。
本文数据可用性指向 ADSP/NIAGADS，已打开
[NG00067 ADSP Umbrella](https://dss.niagads.org/datasets/ng00067/)，原始个体数据受控，未申请、未下载。
本次个人阈值比较不需要这些上游文件；不得声称已经运行全套PRS计算。

全文和补充材料未点名其他本研究专用GitHub、Zenodo或OSF成品发布；按DOI搜索没有找到额外发布。
