# 原文与实现核对

研究设计：人体既有队列资料的横断面二次分析，建立多元线性回归并在另外两个队列交叉验证；不是随机试验、纵向适能变化研究或综述。PubMed PMID 16168867标注Journal Article和Research Support, Non-U.S. Gov't。

全部样本组：方法及摘要为NASA 1,863（男性1,458、女性405），ACLS 46,190（男性35,826、女性10,364），ADNFS 1,706（男性853、女性853），按该口径合计49,759。NASA女性表3却印401，与方法的405不一致，未擅自修正；按表2/3合计NASA为1,859。本技能不使用样本量计算个人输出。三组均为20–70岁；各自建模，再把每个方程用于其余两组。个人工作表选择NASA，ACLS与ADNFS是其外部交叉验证来源，没有额外病例/对照或随机分组。

物种：人（human；PubMed MeSH Humans）。没有动物或细胞实验。

利益冲突：192页声明作者未报告财务利益冲突；研讨会部分由Masterfoods Incorporated支持。185页作者单位包括Polar Electro（Laukkanen），保留此企业关联，不将其改写为独立于原文的利益冲突结论。

| 论文声称什么 | 补充表里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| 表5打印NASA、ACLS、ADNFS三组截距和所有回归项 | 原文未点名补充表，所需系数均在正文表5 | 未点名代码仓库；本地实现NASA表5与图1 | 不使用Jackson 1990原八档方程或其他非运动适能方程 |
| 图1为日常使用选定NASA工作表 | 活动五档及对应分数直接在图1 | 只查五档得分，不把等级整数直接加到MET | 不把运动本身的MET消耗当作最大适能 |
| 191页算例给出9.02 MET | 未找到可解决算例差异的精确系数 | 印出系数得到约9.46 MET；验证为draft | 第三方计算器未用于拟合或修订系数 |
| 交叉验证有群体适用性，也有系统偏差 | 表6为队列相关系数和残差 | 不给个人置信区间或死亡风险 | 图1底部临床参照不作为个人风险分档 |

## 已查看的来源与文件审计

核对日期：2026-12-04。任务明确本机无订阅全文缓存。全文及网页临时文件仅放在/tmp，不进仓库。

- [DOI文章页](https://doi.org/10.1016/j.amepre.2005.06.004)、[ScienceDirect文章页](https://www.sciencedirect.com/science/article/pii/S0749379705002151)：检索返回的期刊文章页面内容可读，包含出版信息、摘要和正文节选；实时web open失败，curl所得HTML显示CPE00001/Cloudflare访问错误。不能据此断言实时页面没有附件。
- [AJPM全文页](https://www.ajpmonline.org/article/S0749-3797(05)00215-1/fulltext)：实时访问失败。AJPM索引PDF也定位到同一期刊全文。
- [新墨西哥大学托管期刊PDF](https://www.unm.edu/~lkravitz/Sports%20Physiology/Jurca.pdf)：完整9页、页码185–193；已下载阅读全文，提取表1–6，并将190页图1渲染为图片逐项核对（其主体未被pdftotext识别）。不是摘要或另一版本的预印本。
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/16168867/)：作者、卷期年、文章类型和物种核对。
- 在完整PDF及可取得的文章索引内容中未发现Supplementary Tables、Appendix、eMethods、GitHub、Zenodo、OSF或释放的数据文件链接；额外按DOI检索补充材料也未定位到文件。因此没有已知但未打开的补充文件，仍保留实时出版社附件列表无法独立核验的访问限制。本文计算所需所有常数都已在完整PDF核实。

表格列核对：表1为Activity Level及NASA/ACLS/ADNFS问卷描述；表2/3为Variable及三队列男性/女性均值、SD、活动百分比；表4为Variable及三队列相关系数；表5为三队列、因变量、运动方案、截距、性别、年龄、BMI、静息心率、四个非参照SR-PA项、R、R²、SEE；表6为Regression model、Data source、Cross-validity correlation、95% CI、Residual score和95% CI。图1为五档活动得分、方程输入栏、系数和截距，以及未用于个人分类的临床背景参照。
