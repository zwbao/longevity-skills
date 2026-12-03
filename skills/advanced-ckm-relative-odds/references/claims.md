# 证据与实现核对

论文：Liang 等，npj Aging 12, 136 (2026)，doi:10.1038/s41514-026-00428-z；同行评审 Brief Communication。文章页在线日期2026-06-16，版本记录2026-10-05，卷期年均为2026。

研究设计：三个中国队列的基线横断面患病率及相关因素分析，另有CHARLS和CLHLS分期分布的纵向比较；技能只实现S5的基线横断面关联模型，不是随机试验或预测模型验证研究。

全部样本组：CHNS 2009纳入6604（≥30岁），CHARLS 2011纳入9077（≥45岁），2015随访8069；CLHLS 2012纳入1789（≥65岁），2014随访1035。基线合计17470。S8–S10报告排除者分别为CHARLS 8237、CLHLS 183、CHNS 1247，是缺失资料比较组，不是外部验证组。CLHLS百岁亚组2012共345（男61、女284），2014共124（男26、女98），包含在相应队列内，不另加总。没有独立训练/验证拆分或临床对照试验。

物种：人（human，原文Chinese adults）；没有动物或细胞实验。

利益冲突：Competing interests原文“The authors declare no competing interests.”。资助为南方医院研究基金2025B023及广州市科技项目2024A04J5166；作者称资助方未参与设计、数据分析、写作或发表决定。

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名或相关方法的区别 |
| --- | --- | --- | --- |
| 年龄、性别、吸烟和BMI与晚期CKM相关 | S5为三个队列分别给出Age、Sex、Marriage、Education、Smoke、Drink、BMI的OR、95%CI、P及参照组 | Code availability为Not applicable，未发布模型代码；本技能计算主效应OR乘积 | 不是PREVENT、China-PAR或CKM临床分期工具 |
| 男性年龄相关增加更陡 | S6列Cohort、Interaction term、OR (95% CI)、P value；只给age × male的交互OR | 未发布交互模型的完整主效应；本技能不拼接S6 | S5主效应模型和S6交互模型不能混为同一方程 |
| 年龄、性别标准化的分期患病率不同 | 表1、表2为患病率；S4列队列、N、各期粗患病率及95%CI；图1、图S1为人群比例趋势 | 本技能不把患病率当作截距或个人预测概率 | 个人OR不等于患病率、概率比或未来事件风险 |
| 第三期“超过99%”由CVD risk only贡献 | S7列Sex、Contributions、各队列Count与Percent；CHARLS女99.28%、男99.09%，CLHLS女90.75%、男94.97%，CHNS女95.47%、男98.94% | 本技能不采用这段泛化表述计算或输出个人结果 | 正文概括不适用于全部队列，应按S7具体列报告 |
| 缺失数据可能保守低估 | S8–S10列Variables、Excluded、Included、P、SMD；S9的Glucose SMD 0.379等提醒不能概括所有代谢指标均<0.20 | 没有原始分析代码；本技能不重算缺失选择偏倚 | S10 Sex=male Included 3540与S3女性数相同，存在标签不一致，不作为模型参数 |
| 分期定义 | S11列CKM syndrome stages、Definition，含BMI/WC、代谢指标、CKD及临床CVD条件；10年CVD风险阈值20%但未指定完整风险方程 | 本技能没有分期算法 | 不从S11自行补全CVD方程，也不按其他指南替换原定义 |
| 基线描述 | S1–S3列Variables、Overall、CKM Stage 0–4、P；提供类别及年龄年、BMI等单位上下文 | 不拟合、不给缺失项补队列均值 | CHARLS BMI标准差及CLHLS血糖单位等表内异常不被默默修正 |
| 报告透明度 | STROBE检查清单；无隐藏附录模型参数 | 没有GitHub、Zenodo或OSF成品链接 | 数据入口不是拟合模型发布包 |

公开数据入口和所有材料访问记录见contract.md。未下载原始个体数据、未复跑完整统计分析。程序的单项OR核对只覆盖参数与编码，validation保留draft。
