# 证据与材料核对

研究设计：原创人群纵向队列预测模型开发，非随机试验；[PubMed PMID 16914401](https://pubmed.ncbi.nlm.nih.gov/16914401/)及Europe PMC元数据标为Journal Article、Research Support, Non-U.S. Gov't。卷期为The Lancet Neurology 2006;5(9):735–741。

样本：北卡累利阿项目和FINMONICA在1972、1977、1982、1987年的四批独立人群样本；存活至1997年底且符合地区/年龄条件者2293人，随机邀请2000人，1998年复查1449人。40人未完成后续临床阶段被排除，分析1409人（女性875、男性534）；痴呆61人，其中48人符合阿尔茨海默病标准；非痴呆1348人。基线年龄39–64岁、复查65–80岁，平均随访20.9年。变量缺失导致分析样本不同：表3模型1合计1350人/60例，模型2为1318人/57例。这些合计来自表3各行相加，不能与总体1409/61混同。未提供独立外部验证队列。

物种：人（human / Humans），无动物或细胞实验。

利益冲突：740页作者声明无利益冲突。资助包括芬兰科学院老龄项目、Kuopio大学医院EVO资助、美国Alzheimer’s Association及作者个人研究资助；资助方未参与设计、采集、分析、解释、写作或投稿决定。

| 论文声称什么 | 补充表实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| 表2两模型将中年类别相加，736页将总分映射为风险 | 所用数据全部在正文；全文未点名补充表，未取得独立补充文件 | 全文未链接代码仓库；本技能按正文重写，不声称运行作者程序 | CAIDE的后续验证、应用程序或不同随访时长模型均不用于补齐参数 |
| 表3给出原队列五个分数组的观察比例 | 表3为正文表，不是补充文件 | 冻结查表；不重建原始队列 | 后续40年风险不是此处20年风险 |
| 表4给出两模型低、中、高风险类别及预测百分比 | 正文印出的可复现实例 | 测试对照六个总分与百分比 | 不从在线计算器输出反推常数 |
| 风险排序有区分能力，但仍需其他人群验证 | 未取得外部验证材料；正文也未报告独立验证组 | 不估计中国人群校准，不模拟干预效果 | FINGER等后续干预研究不等于这篇模型开发研究 |

摘要中高年龄概括为≥47；表2进一步分47–53和>53。正文叙述提及部分人胆固醇≥6.5，但评分表明确分≤6.5/>6.5；本技能严格按表2。表2含原始β、OR与Score，评分使用Score。表3模型2相邻组比例不单调是刊载结果，保留原值。

## 访问记录（2026-12-04）

1. 用户说明本机无浙大全文缓存路径，未将任何缓存全文或PDF复制到仓库。
2. [DOI/出版页](https://doi.org/10.1016/S1474-4422(06)70537-3)、[The Lancet全文页](https://www.thelancet.com/journals/laneur/article/PIIS1474-4422(06)70537-3/fulltext)、[ScienceDirect文章页](https://www.sciencedirect.com/science/article/pii/S1474442206705373)、其abs及PDF路径均尝试，直接访问受限/403。搜索索引可读出版社摘要。web-access的CDP检查发现Chrome端口，但代理连接超时，未获得浏览器页面。
3. [Elsevier文章API](https://api.elsevier.com/content/article/PII:S1474442206705373?httpAccept=text/xml)返回核心元数据、openaccess=false，没有全文或附件清单。不能将该响应当全文。
4. PubMed及[Europe PMC API](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:16914401%20AND%20SRC:MED&format=json&resultType=core)核对出版类型；无PMCID，inPMC/inEPMC均为N，全文链接需订阅。
5. [OpenAlex记录](https://api.openalex.org/works/https://doi.org/10.1016/s1474-4422(06)70537-3)未列开放PDF，列出的[Julkari机构记录](https://www.julkari.fi/items/10c45127-fe84-43ae-bcb7-f61d39788d39/full)有书目信息但文件区无下载；[赫尔辛基大学记录](https://researchportal.helsinki.fi/en/publications/risk-score-for-the-prediction-of-dementia-risk-in-20-years-among-/)只有DOI入口。ResearchGate索引提示需请求全文。
6. 实际阅读全文来源：[Academia的原文全文转录](https://www.academia.edu/13561461/Risk_score_for_the_prediction_of_dementia_risk_in_20_years_among_middle_aged_people_a_longitudinal_population_based_study)，含735–741页正文、表1–4、图注、利益冲突、致谢和参考文献。此处是论文原文而非后续综述；表格转录双栏混排，按每模型的Score列核对，表4用于独立算例验证。
7. 全文没有指向Supplementary Table、Appendix、eMethods、GitHub、Zenodo或OSF的链接。额外按DOI/PII查找补充材料，没有识别到本论文独立附件链接。**出版社实时附件列表未能打开，不能声称全部附件为空；本技能所需每个数均已在可读原文中找到，不依赖未取得材料。**

本文未发布供本技能使用的原始个体数据下载链接，因而不重算AUC、不重新拟合。复现仅限印出的算法和算例。
