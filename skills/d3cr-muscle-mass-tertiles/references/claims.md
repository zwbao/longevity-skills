# 原文核查

Banack 等，2026，The Journals of Gerontology, Series A，81(10):glag200。
DOI: https://doi.org/10.1093/gerona/glag200 。研究为人体横断面分析，非干预试验结局或综述。

全部研究样本：WHI 2382 名绝经后女性，年龄 74.9–101.5 岁、均龄 84.5 岁。
相对与绝对三分位组各 794 人；无独立外部验证队列或病例/对照组。
WHI 原始总队列 161808 人不是本分析样本。MrOS 与 SOMMA 是背景引用，不是本文验证组。
身体功能各项存在不同的可用样本数，不能把 2382 当作每项测量分母。
物种：人（human / Homo sapiens）；无本文动物或体外实验。
利益冲突：原文声明无。资金来自 NIH/NHLBI 的 WHI 合同及 NCI 的 Ms. LILAC 资助。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或相关项目 |
|---|---|---|---|
| 肌量与身体表现和自报功能受限关联 | S1 为绝对肌量分组；S2 为相对肌量与自理活动；S3–S5 为调整后关联 | 未提供分析代码链接；本文仅说明使用 R Studio | D3Cr 检测算法与本技能分档不是同一计算 |
| 两种肌量按三分位分组 | S1 印绝对切点，S2 再次印相对切点 | 本技能只计算比值与分组，不重拟合模型 | DXA、BIA 与 D3Cr 不可互换 |
| 调整后的身体表现均值 | S1-A：行走、单腿站立、起立、半串联平衡；S1-B：左右握力；S1-C：EPESE 与 Look AHEAD SPPB | 没有用图上均值预测个人 | 组均值不能视为某位用户的得分 |

## 逐项材料与列名

- 正文表 1：Total、T1、T2、T3、p-trend；相对肌量组头明确定义 <0.231、≥0.231 且 <0.277、≥0.277。
- 正文表 2：Total、T1、T2、T3、p-trend；身体表现均值和标准差。
- 正文表 3：Total、T1、T2、T3、p-trend；自报功能与久坐。
- 正文表 4：D3Cr muscle mass (kg)、D3Cr muscle mass/kg；各结局 T1/T2/T3 与每 SD 的 PR、95% CI。
- S1：T1 (<15.6)、T2 (≥15.6-<18.8)、T3 (≥18.8)、Total、P-trend；人口学和人体测量，kg 为绝对肌量单位。
- S2：Total、T1 (<0.231)、T2 (≥0.231-<0.277)、T3 (≥0.277)、P-trend；各自理项目 Able/Unable。
- S3：D3Cr muscle mass (kg)+weight、D3Cr muscle mass (kg)+BMI；PR 与 CI。
- S4：绝对肌量 Model 1/2/3；逐步加入混杂因素后的 PR 与 CI。
- S5：相对肌量 M1/M2/M3；逐步加入混杂因素后的 PR 与 CI。
- S1-A/B/C：三张嵌入 EMF 图均打开，读取了图形与文本记录。其数字是调整组均值，不是个人算例。目录另列“Supplementary Figure S1. Additional information on data collection timeline”，实际文件仅有三张上述图，未找到另一个时间线图；不假定它不存在于作者其他版本。

## 不一致及处理

摘要 SPPB 为 T1 7.0、T3 7.8；结果段为 7.0、7.8、8.2；表 2 列出 7.2、8.0、8.4。S1-C 是调整后 EPESE 分数，不能与前述直接混用。技能不输出 SPPB。
正文表 1 黑人 291、白人 1988；S1 为 356、2010，虽总样本相同仍不一致；不把这些人数当作切点验证。
方法写 modified Poisson 和 PR，摘要及表 4 注释却写 logistic，讨论亦出现 OR。本文不给可复算个人概率的完整模型，技能不输出疾病关联数值或概率。
相对切点在表 1、表 3、S2 一致；绝对切点明确在 S1，未发现与其冲突的另一套切点。

## 获取记录（2026-12-04）

无指定订阅缓存。出版社文章页及 DOI 入口访问失败，但出版社最终版 PDF 可读：
https://academic.oup.com/biomedgerontology/advance-article-pdf/doi/10.1093/gerona/glag200/70683995/glag200.pdf

完整正文读取自 https://pmc.ncbi.nlm.nih.gov/articles/PMC13589783/ ，并与 Europe PMC XML 核对：
https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13589783/fullTextXML

PMC 的 DOCX 直链受到访问验证；从以下官方接口成功获取单文件压缩包，打开所有五表和三图：
https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13589783/supplementaryFiles

其中 glag200_supplementary_data.docx 的 SHA256 为
`6e8c860d5160738eacf7a47a95d273d02695e9bfa85da9b1b8d16049275207b7`。
补充文件关系清单无外部代码或数据链接。全文 Data availability 说明 WHI 数据需申请并获方案批准，无 GitHub、Zenodo、OSF 等发布成品链接。
完整下载和图像仅在临时目录审阅，未复制进仓库；只冻结所需四个切点及必要核查记录。
