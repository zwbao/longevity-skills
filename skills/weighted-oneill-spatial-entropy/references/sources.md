# 已打开的来源

核查日期：2026-12-04。用户告知本机无订阅缓存目录，未使用或复制任何订阅缓存。
下载的原文、补充材料及第三方仓库均留在任务临时目录，不收入技能。

| 来源 | 地址或标识 | 已读内容 |
|---|---|---|
| Wiley 正文 | https://onlinelibrary.wiley.com/doi/full/10.1111/acel.70596 | 全文、式（1）、图注、数据声明、利益冲突和附件目录 |
| PubMed | https://pubmed.ncbi.nlm.nih.gov/42313507/ | Journal Article、卷期、作者、DOI、PMCID |
| Europe PMC 全文 XML | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13277748/fullTextXML | 已获取完整文本及 MathML 公式；对应期刊版，不是预印本 |
| PMC 文章页 | https://pmc.ncbi.nlm.nih.gov/articles/PMC13277748/ | 文章 HTML、两个附件链接；网页工具初次遇验证页，普通请求后读到文章 |
| Europe PMC 附件包 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13277748/supplementaryFiles | ZIP 下载完整，解压并读取两份 DOCX 的全部文字、表格及 Data S1 的 12 幅嵌入图；查看主文图 1 |
| 被引用的方法论文正式版 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13058231/fullTextXML | Spatial Entropy of Brain Network Landscapes: A Novel Method to Assess Spatial Disorder in Brain Networks；读取空间定义及 Code Availability 以定位作者代码，不作为本文的人群证据 |
| 作者方法代码 | https://github.com/rlyday/brain-network-spatial-entropy | 已克隆，commit `0256f55b7eb92a46f68b046ce8181bd154712510`，唯一文件 entropyCalc.m；无测试数据、无期望结果 |

## 两个附件的文件名对应

PMC 的 s001/s002 顺序与 Wiley 的 Data S1/Data S2 名称相反，以实际内容识别：

| Wiley 文件名 | PMC 文件名 | SHA-256 | 内容 |
|---|---|---|---|
| acel70596-sup-0001-DataS1.docx | ACEL-25-e70596-s002.docx | 1c334d406ed692dc3592fe8ea5547f5b269e17d0898fc582bbbb84f1a1d5a550 | Extended Methods、Extended Results、表 S1、图 S1–S12 |
| acel70596-sup-0002-DataS2.docx | ACEL-25-e70596-s001.docx | b79f9be472e779632719f92589b98ac422faf4713f1cc280902773107ba13f15 | Aging Cell Author Checklist |

Wiley 的 action/downloadSupplement 和 doi/suppl 路径返回 403；Europe PMC 网页
附件路径也返回 403，PMC 直接附件路径为下载验证页。最终通过 Europe PMC
官方 supplementaryFiles 接口取得 ZIP，所有目标附件均已读取，并非依据链接说明推测内容。

## 表格与图的内容核对

Data S1 表 S1 列名：Variables；Older Adults (n = 192*)；Younger Adults (n = 30)；p-value。
行包括 Age、Expanded Short Physical Performance Battery、Body Mass Index、
Systolic Blood Pressure、Fasting Glucose、MoCA Adjusted/Raw Total Score、
Digit Symbol Substitution Task Score、Trailmaking A/B Time、fMRI Volumes Removed Due to Motion。
数值列为组均值±标准差和 Welch 比较 p 值，没有 p_a、p_ab、个人 H_O、回归系数或截距列。

图 S1 是 Spearman 相关矩阵，S2 头动调整，S3 年龄组×BMI 交互，S4 年龄回归，
S5 糖尿病，S6 空腹血糖，S7 高血压，S8 收缩压，S9 血糖与血压调整，
S10 身体活动组别，S11 Leiden 社区算法，S12 灰质体积。
相关系数、T 值、坐标和颜色刻度均不能作为空间熵公式的个人输出示例。

Data S2 表格列涉及 Title、Authors、Manuscript Type、字符/摘要字数、引用数、
图号、彩色/灰度、单双栏尺寸与字体等投稿要求；没有计算参数或实例。

## 代码与数据可得性

目标论文未直接发布 GitHub、Zenodo 或 OSF 链接。数据声明为向通讯作者申请，
因隐私或伦理限制不公开。未申请私人数据。被引方法的代码已读取；其 NIfTI
读写依赖是通用工具，并不提供本文的个人影像或拟合参数。未安装或运行 MATLAB。
本技能只使用印出的公式，不复制第三方代码、图像、全文或补充材料。
