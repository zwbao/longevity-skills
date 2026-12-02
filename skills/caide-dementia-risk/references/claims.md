# 来源、样本与声明核对

- **研究设计**：纵向人群队列，原始模型开发研究。PubMed PMID 16914401标为Journal Article与Research Support, Non-U.S. Gov't；不是综述或随机试验。年份采用卷期2006年（5卷9期，735–741页）。
- **全部样本组**：CAIDE来自1972、1977、1982或1987年North Karelia Project及FINMONICA的四次独立人群抽样。符合晚年生存、地域与年龄条件的目标人群2293人，随机邀请2000人，1998年参与1449人，排除未参加第二临床阶段的40人，分析1409人；其中1348人未患痴呆、61人患痴呆，后者48人符合阿尔茨海默病标准。女性875、男性534。无独立外部验证组。基线年龄39–64岁、均值50.4岁，复查65–80岁；平均随访20.9年。表1注明年龄缺失1、教育21、吸烟1、APOE35、活动39，按分析排除缺项；表3模型1完整积分各组总人数1350、痴呆60，模型2为1318、痴呆57，不能将1409声称为每个完整模型的有效样本数。
- **物种**：人（human / Homo sapiens），没有该论文自身的动物或细胞实验。
- **利益冲突**：第740页声明无利益冲突。研究由芬兰科学院Aging Program、Kuopio University Hospital EVO拨款、美国Alzheimer’s Association等资助；MK另获芬兰科学院、瑞典工作生活与社会研究委员会及Gamla Tjänarinnor Foundation支持，TN获Helsingin Sanomain 100-vuotissäätiö支持。第737页说明资助方未参与研究设计、数据采集、分析、解释或写作。

| 论文声称什么 | 补充表里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| 中年常规指标可构成20年痴呆积分；正文表2提供两模型完整积分 | 已读全文未引用补充表；出版社附件目录访问受限，不能断言网站绝无附件 | 原文未发布/点名代码仓库；本实现直接转录Score列 | 后续CAIDE改编、FINGER入组评分或其他风险计算器不作为原始参数来源 |
| 第736页给出积分作为连续变量的logistic方程 | 截距、20年随访贡献、积分系数均在正文，无需从附件补齐 | 本技能用正文打印的六个常数 | 表2原始多变量logistic系数模型不等于这里的积分方程 |
| 表3报告各积分组的观察发生率 | 表3列为Score、All/demented (n)、Risk (95% CI)，两模型各一组 | 不把组发生率写成个人的公式概率；个人概率来自方法段 | 摘要的1.0%、1.9%、4.2%、7.4%、16.4%对应基础版分组发生率 |
| 表4打印低、中、高风险实例 | 表4列出六组分类输入、积分及概率；均在正文 | 两版六例均有复现测试 | 不使用第三方计算器生成测试期望值 |
| 模型分辨能力需要外部验证，且受到生存选择限制 | ROC图给出模型1 AUC 0.769、模型2 0.776；不代表个人概率 | 不把AUC、敏感度或阴性预测值作为个人结果 | 模型1≥9、模型2≥10仅为本文筛查积分线，不是治疗阈值 |

## 材料查找与访问日志

核对日期：2026-12-03。用户注明此机器无馆藏缓存，未复制任何缓存全文到仓库。

1. [DOI入口](https://doi.org/10.1016/S1474-4422(06)70537-3)、[Lancet全文页](https://www.thelancet.com/journals/laneur/article/PIIS1474-4422(06)70537-3/fulltext)及另一路abstract入口均尝试；工具无法访问，直接请求得到“Just a moment”验证页。
2. [ScienceDirect文章页](https://www.sciencedirect.com/science/article/pii/S1474442206705373)和[Elsevier文章API](https://api.elsevier.com/content/article/PII:S1474442206705373?httpAccept=text/xml)均尝试，无法取得正文/附件目录。web-access的CDP前置检查连接超时，无法通过该浏览器补读。
3. [作者名下Academia全文](https://www.academia.edu/13561461/Risk_score_for_the_prediction_of_dementia_risk_in_20_years_among_middle_aged_people_a_longitudinal_population_based_study)经网页工具成功取得全部7页文字，包括四张表、ROC图数值、参考文献与声明。这是本实现的正文来源；未将全文存入仓库。直接curl访问同页被拦，不能声称已下载PDF或视觉核对PDF。表4独立打印实例为参数转录提供数值交叉检查。
4. [PubMed](https://pubmed.ncbi.nlm.nih.gov/16914401/)用于核对书目信息与出版类型；[Europe PMC文章入口](https://europepmc.org/article/MED/16914401)访问失败。
5. [OpenAlex记录](https://api.openalex.org/works/https://doi.org/10.1016/s1474-4422(06)70537-3)返回closed、无开放PDF；记录另列PubMed和[Julkari条目](https://www.julkari.fi/handle/10024/83796)，后者尝试访问失败。[赫尔辛基大学出版记录](https://researchportal.helsinki.fi/en/publications/risk-score-for-the-prediction-of-dementia-risk-in-20-years-among-/)只有书目信息和DOI链接。
6. 检索DOI加supplement以及标题加PDF；没有定位到本篇原文的补充文件、公开代码或公开数据。检索出现后续验证论文的补充表，并非本研究附件，未用其替代参数。

访问限制是出版社附件列表尚未独立确认，**不是**“参数未公布”。本实现全部权重、切点、方程常数和验证数值在已读取正文中齐全。若今后找到勘误或附件，应重新对照并更新。
