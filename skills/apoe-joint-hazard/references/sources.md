# 来源与材料清单

核查日期：2026-11-30。没有用户提供的本地订阅缓存路径；未将任何全文或补充文件原件复制到仓库。只冻结实现所需的事实系数及简短复现引文。

- medRxiv文章页：https://www.medrxiv.org/content/10.64898/2026.11.06.26367441v1 。搜索索引可读题名和摘要；直接HTML全文、PDF及supplementary-material路径被403/Cloudflare拦截。
- PMC文章：https://pmc.ncbi.nlm.nih.gov/articles/PMC13779053/ 。网页直连出现reCAPTCHA。
- PubMed：https://pubmed.ncbi.nlm.nih.gov/43060060/ 。核对作者、日期2026-11-09、Preprint类型及PMC标识。
- 实际完整正文：https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13779053/fullTextXML 。取得并读取完整JATS文本、方程和图注。
- 实际全部附件：https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13779053/supplementaryFiles 。ZIP包含media-1.docx、media-2.xlsx及正文图像。
- Supplement 1（media-1.docx）：读取Supplementary Note敏感性分析说明和图S1–S11图注；DOCX关系文件只有内嵌图片和文档部件，没有外部研究代码/数据链接。
- Supplement 2（media-2.xlsx）：逐张打开S1–S18；读取单元格、表头、数字显示样式，未发现外部工作簿链接。
- 所读取完整正文与附件未列本研究GitHub、Zenodo或OSF发布链接。S10中的DOI为上游GWAS论文引用，不是本研究发布的数据或代码；未为本技能重新计算PGI，也未获取受控HRS个体数据。

## 文件核验指纹

原件仅保存在本次执行的临时目录，以下SHA-256供核验来源版本：

- 26367441.xml: `3b9229636bf3543b7d65159b636c3b48b74b8d175efb8582e8cf3131f903fb2c`
- media-1.docx: `0d85e58f95b539e26ee9162b2a8633361553678169b906409a615a00bb577213`
- media-2.xlsx: `84846b2aeb83fc5eae525a3a8a0ae19d32b4ab3bc31feb16aec944b7a01921b3`

## 全部补表用途与列名

S1–S8、S13–S16的Model Parameters分块含Predictor、N、认知Level和change的Beta/S.E./p，以及Unique (Direct) Effect on Log Dementia Hazard的Beta/S.E./Hazard/95% CI Hazard/p。Mediation Analysis分块含Total Effect与两条路径，各有Beta、S.E.、Hazard、95% CI Hazard、p，路径还含% of Total。本实现只取总效应Beta，测试核对对应Hazard。

- Table S1. Parameter estimates from joint growth-survival models of change in general cognition over time for confirmatory factors in LBC and HRS european ancestry subsample.
- Table S2. Parameter estimates from joint growth-survival models of change in total cognition  scores over time for polygenic indices in european ancestry participants in HRS.
- Table S3. Parameter estimates from joint growth-survival models of change in total cognition  scores over time for polygenic indices in african-like ancestry participants in HRS.
- Table S4. Parameter estimates from joint growth-survival models of change in total cognition  scores over time for polygenic indices in admixed american ancestry participants in HRS.
- Table S5. Parameter estimates from joint growth-survival models of change in total cognition scores over time for baseline epidemiological risk factors in the full HRS sample.
- Table S6. Parameter estimates from joint growth-survival models of change in total cognition scores over time for baseline epidemiological risk factors in the polygenic score (EUR-like) HRS subsample.
- Table S7. Parameter estimates from joint growth-survival models of change in total cognition scores over time for baseline epidemiological risk factors in self-reported black sample.
- Table S8. Parameter estimates from joint growth-survival models of change in total cognition scores over time for baseline epidemiological risk factors in self-reported hispanic sample.
- Table S9. Modifiable dementia risk factors from the Lancet 2024 Commission report and corresponding epidemiologic and genetic measures in HRS.
- Table S10. GWAS sample sizes and sources by ancestry.
- Table S11. Descriptive statistics of HRS sample at baseline measurement.
- Table S12. Years of education coding in HRS.
- Table S13. Parameter estimates from joint-growth survival model sensitivity analyses with dementia scores based on proxy respondents.
- Table S14. Parameter estimates from joint growth-survival models of change in TICS scores over time in HRS.
- Table S15. Parameter estimates from joint growth-survival models of change in immediate recall scores over time for epidemiological risk factors in HRS.
- Table S16. Parameter estimates from joint growth-survival models of change in immediate recall score for polygenic indices in HRS.
- Table S17. Description of standardized cognitive test scores across assessments in LBC1936.
- Table S18. Parameter estimates from the multivariate factor of curves growth curve model in LBC1936.

S9列为Lancet Risk Factors、PGI、Epidemiological Predictor、Years Epidemeological Predictors Assessed；S10列为Phenotype、三组祖源Cases/Controls/Total sample size、Full citation；S11为Variable/M/SD/Min/Max；S12为Years of Schooling/Degree/Education；S17为各认知测验分波N/M/SD；S18为Cognitive domain、Unstandardized loadings、Standardized loadings、Residual variances and covariances。

## 冻结的计算材料

`scripts/presets.py::TOTAL_BETA` 是补表S1/S3/S4对应三个Beta单元格的直接抄录。`skill.json::validation.examples`保留相应显示的表格单元格引文。没有重发原始附件，也没有从第三方实现借入常数。
