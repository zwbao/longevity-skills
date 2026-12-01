# 文献核查

- 研究设计：人群观察性纵向 AGNES 队列，基线 2017–2018、随访 2021–2022；不是随机试验。PubMed PMID 42690677；卷期 81(10)，2026。
- 样本：芬兰 Jyväskylä 社区居住者，基线年龄 75、80、85 岁；联系 2791 人，正文称参与者 1021 人（57% 女性），其中 910 人实验室评估、409 人有组合传感器数据，最终随访分析 295 人（184 女性、111 男性）。无独立外部验证组。正文 Table 1 的可用人数随变量变化（相对 MVPAEE 291 人；基线 6MWD 291、随访 236），回归使用多重插补，不把不同人数混为完整病例数。
- 物种：人（human / Homo sapiens）；没有动物或细胞实验。
- 利益冲突：Conflicts of interest 原文为 “None declared.”。基金来自 Academy of Finland 与 European Research Council。
- 材料差异：补充 eFigure 1 的 Baseline questionnaires and interviews 为 **1062**，正文为 **1021**，保留差异，不擅自统一。二者实验室 910、有效基线传感器 409、随访 295 一致。

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名或相关方法 |
|---|---|---|---|
| Methods / Exposure：个人步行 PAEE 乘 142/187 得相对 MVPA 阈值；固定阈值 142 J/kg/min | 未增加校准参数；eTables 1–3 为关联模型，eFigures 1–3 为样本流程、散点及重分配预测 | 论文未链接研究专用公开代码仓库；本工具只实现这条换算 | 不是 40% 氧耗储备、心率储备或最大心率百分比，也不是普通步数分档 |
| 较高相对 MVPAEE 与较少 6MWD 衰退有关，绝对 MVPAEE 未见相同关联 | eTable 1：绝对变化的标准化 β、95% CI，分别绝对/相对切点与 6MWD/FTSTS；相对 6MWD β 0.41，CI [0.23, 0.59] | 没有可核对的研究成品代码 | 是观察性关联，不是运动干预效果 |
| 活动段长度未独立解释主要相对功能变化结局 | eTables 2–3：按 30 秒、1/5/10/30 分钟列 Bouted vs Non-bouted、Total MVPAEE vs Light PAEE 的 βilr、95% CI（绝对与相对切点各两列），结局分别绝对 6MWD 与 FTSTS 变化 | 本工具不实现分段、CoDA 或重分配预测 | 不能把主要相对变化与补充绝对变化结果混同；后者有部分显著系数 |
| 正文有重分配 2 kJ/kg/day 的 6MWD 变化示例 | eFigure 3 图注给中心：绝对 light/non-bouted/bouted 为 25.9/4.0/1.2；相对为 25.3/4.4/1.4 kJ/kg/day；面板 A 为 light→MVPA，B 为 non-bouted→bouted | 未发布本论文成品预测器；不把图像拟合作为参数来源 | 与个人阈值换算是不同输出 |

补充 eFigure 2 的文字为 r=0.86、95% CI 0.83–0.89，点按基线六分钟步行距离着色。eFigure 1 的全部人数已从原图核对。eTable 2 有可疑置信区间文字（例如 10 分钟绝对切点 Total MVPAEE 行为 [0.48, -0.09]），仅记录，不自行纠正或用于计算。

## 来源与获取状态（2026-12-01）

- [出版社文章页](https://academic.oup.com/biomedgerontology/article/81/10/glag219/8782782)：已打开条目，直接全文下载遇 Cloudflare/重定向；Jina 同样返回验证页。CDP 前置检查连接超时，未进入用户标签页。
- [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13626715/)：完整 HTML 已取得并读完方法、结果、讨论、声明及表格；PMC PDF 路径未成功下载，不作为已读 PDF。
- [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13626715/fullTextXML)：成功，核查补充文件和外链。
- [补充附件接口](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13626715/supplementaryFiles)：成功返回 ZIP，内有 glag219_supplementary_data.docx 和正文 Figure 1 两种图像格式；DOCX 已全部打开。PMC 的两个直接 DOCX 路径均返回验证码 HTML，不能误当作有效下载。
- [AGNES 数据元数据](https://doi.org/10.17011/jyx/dataset/83811)：DOI 及 JYX handle 页面尝试后超时或 robots 拒绝；正文数据声明明确个体数据须申请，不是公开下载文件。没有取得个体数据，没有拟合新常数。

所有个人计算常数仅来自正文 Exposure；本地源文件仅留在 /tmp，未复制入仓库。主文及 DOCX 未列额外 Appendix、eMethods、GitHub、Zenodo 或 OSF 发布链接。
