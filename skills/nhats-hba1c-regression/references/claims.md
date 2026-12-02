# 证据核对

研究：Iregbu 等，GeroScience，2026；DOI 10.1007/s11357-026-02388-4。
研究设计：2017 NHATS横断面分析；欧洲PMC（PMID 42390686）类型为journal article，出版方标注ORIGINAL ARTICLE。
全部样本：原始1534人；因至少一个关键变量缺失排除483人；完整病例1051人。
分析样本中不受限765、半受限226、完全受限60；二分类分析将后两者合并为286，同一批人，不是独立验证组。
没有病例对照配对或另一个外部验证组。调查加权目标约6844646美国老人，权重只用于原始拟合，不是个人输入。
物种：人（human）；没有动物或细胞实验。
利益冲突：作者声明无 competing interests。资助：Sandra Iiregbu报告CTSI/NCATS资助，Award UL1 TR001436（Funding段姓名原文如此拼写）。

|论文声称什么|表格和附录实际有什么|代码仓库实际算什么|同名或相近项目是什么|
|---|---|---|---|
|调整后居家受限与HbA1c无独立关联|表5三分类、表8二分类，均有截距和全部β、SE、p value|未链接作者代码；本技能仅照印出参数计算|原始NHATS是纵向数据平台，本论文分析仍是横断面|
|心理与社会因素相关|表5/8给抑郁、焦虑、食物券、保险、生活状况等调整系数，两个模型系数不完全相同|不重拟合，不把显著项筛选成简化模型|PHQ-2/GAD-2在此仅是模型指示变量，不作独立临床诊断|
|样本HbA1c均值相近|表1/2/7有分组实测均值、分布；表3给实测分档；表4是未调整回归|不把均值当作模型个人期望，不用表4代替表5|不等同HbA1c化验换算、糖尿病风险评分或血糖目标指南|
|缺失者可能更脆弱|表6纳入1051、排除483，列Included/Excluded/p，续表含缺失数|未下载个体数据，不能验证缺失机制|附录不是新样本，也不是外部验证|

## 已打开的材料和列

- 正式文章HTML（Methods、Results、Discussion、Data availability、Funding、Ethics、Appendix和参考文献）；18页正式PDF。
- 表1：Variables、Overall N (%)、Not homebound N (%)、Semihomebound N (%)、Homebound N (%)、p value。
- 表2：Characteristics、三种居家受限组，各组 n (WGT %) 和 Mean ± SE；实测均值。
- 表3：Characteristics、HbA1c <7%、7 to 8%、>8%；组内分布及交互检验。
- 表4：β、Standard error、p value；未调整，不作为本技能计算参数。
- 表5和表8：Parameters、β、Standard error、p value；两张表分别完整实现。
- 附录表6：Sample characteristics、Included、Excluded、p及Missing。
- 附录表7：Variables、Overall N (%)、Not homebound N (%)、Homebound N (%)、p value。
- 出版方未列单独补充附件或分析代码/数据成品链接。NHATS数据来源页面已核对；个体数据未下载。

## 限制和不一致

表5居家受限两行的β排版上移，按同页Results明确的对应关系使用。摘要的居家受限定义较宽泛，
实现使用Methods的三分类定义；表8再合并为二分类。
Methods将food assistance列为enabling，表格列入need；变量身份与系数不因标题位置而改变。
表6将医疗账单困难标为Medication assistance，与方法和主表名不同；输入按Methods及表5/8的医疗/处方账单困难定义，不能改为是否有人帮助服药。
Methods列出九种共病而各表范围标0–6；本接口限制到印出范围并披露，未推断截断规则。
PHQ-2的回顾期按正文为过去一个月，不能静默套用其他版本；GAD-2回顾期正文未明确，保留未明确状态。
研究没有纳入糖尿病病程、药物方案、依从性、BMI等因素；未提供协方差矩阵、个人预测误差或预测区间。
表中SE是系数或群体均值的不确定性，不是本次个人估计误差。关联不能转为干预目标。
