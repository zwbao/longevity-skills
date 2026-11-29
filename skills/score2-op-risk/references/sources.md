# 材料访问与数据清单

核对日期：2026-11-30。用户说明本机没有浙大缓存目录；没有将缓存全文或原始下载文件复制到仓库。原始文件仅留在 /tmp 的研究临时目录，技能只保存计算所需事实和引用。

- 文章页：[Oxford Academic](https://academic.oup.com/eurheartj/article/42/25/2455/6297711)，DOI 10.1093/eurheartj/ehab312，European Heart Journal 42(25):2455–2467，2021。
- 正式全文：[PMC8248997](https://pmc.ncbi.nlm.nih.gov/articles/PMC8248997/)。web 工具初始遇验证码，但静态 HTTP 成功取回完整文章；Methods、Results、Tables 1–2、Discussion、Funding、Conflicts、Data availability、Appendix 和补充链接均读取。
- 出版社降级文章页：[article-minimal/6297711](https://oup.silverchair-cdn.com/article-minimal/6297711)。读取全部补充链接，均指向同一个 ehab312_supplementary_data.zip，没有第二份独立附件。
- 出版社补充下载地址基路径：`https://oup.silverchair-cdn.com/oup/backfile/Content_public/Journal/eurheartj/42/25/10.1093_eurheartj_ehab312/3/ehab312_supplementary_data.zip`。使用文章页提供的完整签名链接成功下载，不能把网页返回的 HTML 当作 ZIP。
- ZIP 内唯一非目录文件：`ehab312-suppl_data/Supplementary material_20210604_v2.docx`（2,983,120 字节）。打开 document.xml、全部表格、图注及嵌入媒体；不存在独立代码或电子表格附件。
- 可长期引用的补充链接：[PMC 补充包](https://pmc.ncbi.nlm.nih.gov/articles/instance/8248997/bin/ehab312_supplementary_data.zip)。本次该入口返回下载准备页，正式文件通过上面的出版社签名链接取得。
- [剑桥论文条目](https://www.repository.cam.ac.uk/items/b5df96f3-8918-4416-8890-a6d7fcda0c48)，打开列出的两文件：[作者稿](https://api.repository.cam.ac.uk/server/api/core/bitstreams/6574c989-c67b-4849-b366-de9f54f9a5a3/content) 与[补充 PDF](https://api.repository.cam.ac.uk/server/api/core/bitstreams/9b6ae3ce-c7a3-4cdc-90e2-4222adf48505/content)。与正式版本核对参数表，而非把旧图号视为正式编号。
- [PubMed PMID 34120185](https://pubmed.ncbi.nlm.nih.gov/34120185/) 的索引搜索结果包含正式卷期、作者、PMC ID；直接页面工具访问受限。原创模型性质同时由正式全文确认，不把本研究写成综述。
- Europe PMC fullTextXML / supplementaryFiles、旧 NCBI OA 接口曾返回错误或非文件响应；它们的失败不作为“系数未发表”的证据。
- 全文和补充文件没有指向本文的 GitHub/Zenodo/OSF 发布代码或开放个体数据包。只提及 R 3.5.2；Data availability 说明需经队列批准申请。没有可克隆的本文代码仓库，也没有假装执行作者代码。

## 已打开表格及其列

| 位置 | 列与实际用途 |
|---|---|
| 正文 Table 1 | CONOR/ARIC/CPRD/HYVET/MESA/PROSPER/SPRINT 的样本数、招募期、国家、危险因子、随访、主要终点、死亡；用于研究说明 |
| 正文 Table 2 | Men/Women 的 Coefficients (95% CI)、Subdistribution hazard ratios；参数交叉核对 |
| Supplementary Methods Table 1 | region、Men/Female 的 Scale1、Scale2；冻结全部四地区值 |
| Supplementary Methods Table 2 | step、individual LP、original risk、rescaling、HF extension；读取中心、均值、公式 |
| Supplementary Methods Table 3 | Individual risk factor levels、Model coefficients、Calculation；两性全部系数与例值 |
| Table S1 | Endpoints included、ICD10-codes、excluded codes；界定主要复合终点 |
| Table S2 | Countries、Age- and sex-standardized CVD mortality rates、Year collected，按四地区分组；冻结国家名单，不重算 WHO 分组 |
| Table S3 | Age group、Low/moderate Men/Women、High/very high Men/Women；死亡到事件乘数，非个人预测额外乘项 |
| Table S4 | Age group 65/70/75/80/85+、Men/Women；次要心衰终点乘数，产品不使用 |
| Table S5 | Agegroup、Region、Sex、SBP、Smoking%、TC、HDL、Diabetes%、Expected 10-year cumulative incidence%；校准人群量，不是逐人预测例 |
| Table S6 | ASCVD、SCORE2-OP；ARIC/CPRD/MESA/pooled trials 的 Harrell C |
| Table S7 | Harrell C、1-year time-dependent ROC、longer time ROC；不参与个人计算 |

补充方法 Figure 1–2 是流程/校准解释；Figures S1–S10 为国家分布、年龄效应、内部校准、地区发生率、期望/预测校准、外部校准、风险分布、五年风险图、给定风险因子图及十年不确定性图。五年图以 non-HDL 分箱，不提供个体方程所需完整五年常数。

## 下载文件的 SHA-256（仅供来源追溯，不随技能分发全文）

- 出版社 ZIP：`3d83763887832894a6d0b63427f156ee746b9c81a613febface65b32e4ac8481`
- 正式 DOCX：`82e08e8cdb99521ec44c8c25df03731a59a8b580915167603592465228e470ba`
- 剑桥补充 PDF：`5ad3f620754bbf244b93ccf9d09b31b9d157edd625a0580b1d76782e8dc9b973`
