# 论文与实现核对

研究设计：原创人群观察研究。Europe PMC（PMID 42420265，PMC13346421）标记research-article / journal article；非综述。主要菌群—FMI分析为基线横断面关联，所以manifest的evidence为cross_sectional；FMI建模及死亡、髋部骨折和伤害性跌倒分析使用纵向随访。

全部人群：SUPERB在瑞典哥德堡2013–2016年纳入3028名75–80岁社区居住女性，为FMI推导队列，非病例—对照试验。基线粪便样本2398人，排除276名近期使用抗生素者和41名FMI组分缺失者，分析2081人，随访中位7.9年（IQR 7.1–8.6）。FMI在完整队列中按四分位分组，分析子集的无/轻/中/重组分别553/536/521/471人。中国如皋RLAS独立菌种关联验证队列1448人（775女、673男），62–96岁；99例死亡。RLAS缺住院天数、心理QoL和CCI，不能验证FMI本身；不把它称作FMI外部校准。

物种：人（Homo sapiens / human）。本研究分析人体粪便微生物基因组，没有新做小鼠干预实验；讨论中的小鼠结果为引用他文。

利益冲突：F.B.为Implexion Pharma AB及Roxbiosens Inc.共同创始人和股东，接受BioGaia AB与Novo Nordisk A/S研究资助；V.T.持有Roxbiosens Inc.股份。M.L.在本文范围外收取Amgen、Astellas、Meda、Jansen-Cilag、Medison Pharma、Gedeon Richter、UCB Pharma讲课费，及Amgen、Angitia、UCB Pharma、Medac、Gedeon Richter、Pharmacosmos咨询费。其他作者声明无利益冲突。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或相近方法的区别 |
|---|---|---|---|
| FMI整合八个临床/功能/心理维度，权重见图1c | 补充图1为分布；Source Data对该图注明受限；无完整个人八输入例子 | FMI发行版的三个R脚本是菌群多样性、回归和生存关联分析模板，没有FMI构建、权重应用或归一化代码 | FMI不是Rockwood缺陷累积比例、Fried表型或Clinical Frailty Scale |
| FMI比CCI在本队列中更强地关联死亡等结局 | Source Data Fig.1c给分组HR、CI和P；不是基线生存函数或个人输入/预测表 | Survival analysis对用户自备数据拟合调整Cox模型，没有已拟合个人死亡预测模型 | CCI是输入之一；不要用加龄版ACCI再次计龄 |
| 菌种与FMI关联，并在中国队列检查菌种与功能/死亡关联 | Supplementary Data 1–13给菌种和代谢模块的Beta、HR、CI、P/FDR等 | Regression analysis导出回归系数；不意味着文件中有FMI中心化参数 | 中国研究的步行时间、单次椅子起立时间不等于SUPERB测法 |
| 图1c提供八项加总公式 | 表1和Figshare有FMI分布/个人输出，但缺配对的完整输入 | 未实现原式和发布FMI尺度间的转换 | 当前技能输出限定为图示公式加权和，不能对照论文四分位 |

摘要中的“most”关联一致在结果中具体为52.3%至少一个功能或死亡结局方向一致；这不是全套FMI的验证比例。只在研究背景中陈述，个人报告不把群体HR、AUC、菌种数或一致率写成用户结果。
