# 来源与访问记录

核查日期：2026-12-03。无本机浙大缓存路径；未复制任何全文、PDF或缓存文件入仓库。

| 来源 | 访问结果及用途 |
|---|---|
| [medRxiv v2文章页](https://www.medrxiv.org/content/10.64898/2026.04.22.26351478v2) | 直接请求被403拦截，通过web-access允许的Jina读取页面，核对题名、作者、预印本状态与2026-07-08版本 |
| [medRxiv v2全文](https://www.medrxiv.org/content/10.64898/2026.04.22.26351478v2.full-text) | 经Jina读到完整正文、图1–5图注和表1入口，与PMC XML对照方法定义 |
| [PMC全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13370537/) | 直接页面触发浏览器验证；经Jina读到正文 |
| [Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13370537/fullTextXML) | 成功读取完整XML，含表1各单元格、图1–5图注、参考文献、Data availability和Code Availability；无supplementary-material元素 |
| [medRxiv补充材料入口](https://www.medrxiv.org/content/10.64898/2026.04.22.26351478v2.supplementary-material) | 经Jina读取，呈文章页内容，未列文件或附件标签。正文点名的Supplementary Methods、supplementary figures、Supplementary Materials不能下载；没有可记录的附件列名 |
| [medRxiv Data/Code](https://www.medrxiv.org/content/10.64898/2026.04.22.26351478v2.external-links) | 经Jina读取，只列受控UK Biobank/All of Us数据访问说明及发表后发布GWAS统计的计划；无GitHub、Zenodo、OSF或权重链接 |
| [medRxiv v2 PDF](https://www.medrxiv.org/content/10.64898/2026.04.22.26351478v2.full.pdf) | 直接请求403；已有完整正文/XML，不把错误页当PDF |
| [Figure 2原图](https://www.medrxiv.org/content/medrxiv/early/2026/07/08/2026.04.22.26351478/F2.large.jpg) | 直接请求403，未读取像素标注；仅核查正文与图注，不声称图内没有个人算例 |
| [PubMed PMID 42465926](https://pubmed.ncbi.nlm.nih.gov/42465926/) | 核对Preprint/Journal Article、作者、DOI及PMC标识 |

全文引用的REGENIE、LDSC、FUMA、PRSice-2、Seurat、scDRS及MAGMA均是分析方法引用，没有链接到该研究的已训练模型或可运行发布包；此后处理不依赖它们。Code Availability明确计划发表后公开，故不存在本文指定而可供克隆的仓库URL。未对未发布材料内容作否定判断。

运行时仅需Python标准库；skillkit.py和paper_card.py由lsk build复制，测试不联网。
