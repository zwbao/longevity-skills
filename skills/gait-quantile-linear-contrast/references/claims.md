# 证据核对

研究设计：已同行评议的人类纵向观察队列，非随机试验。Europe PMC（PMID 43073376、PMCID PMC13793592）的出版类型为research-article、Journal Article。卷期为npj Aging 12:173 (2026)，作者写作Rafiq等。

全部样本组：CLSA招募51,338名45–85岁成人，其中Comprehensive cohort 30,097名；本研究纳入基线ADL/IADL无受限、两次步速齐全的23,419名。随机拆为特征选择11,707名（训练8,190、测试3,517）与独立的选择后推断11,712名，后者15次多重插补。补充Figure6的地理验证测试组为Ontario 5,234名、Quebec 4,624名，分别用其余省份训练；这些不是额外独立队列，不能和23,419相加。没有外部独立人群验证。

物种：人（human），无动物或细胞实验。

利益冲突：Competing interests声明作者无利益冲突。没有将队列资助等同于作者商业利益。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或相近项目 |
| --- | --- | --- | --- |
| 表2BMI三个分位为线性项，握力第16分位可按印出的斜率计算条件差 | 补充表1列变量、表2列预处理；没有一套完整PSI模型参数 | 未发布研究专用仓库；Figure17仅列R软件环境 | 不是一般步速风险评分，也不是其他队列的步速方程 |
| 年龄、基线步速及若干指标涉及样条/交互 | Figures13–16绘制交互曲线和置信带，无完整系数或可逐点验证的预测输出表 | 无可重建的训练成品；不能从曲线拟合参数 | 不等同于特征筛选阶段的惩罚模型 |
| 表3展示IQR缩放后的效应 | 补充材料没有解释表2/3的系数差异 | 本实现固定表2；只核对第16分位BMI/握力例子 | 不用另一项目的系数补齐 |
| 模型有内部及地理校准评估 | Table4列Test set、Statistics、Estimate、95% CI Lower/Upper limit | 校准截距不是预测方程截距 | 无独立外部验证队列 |

## 打开过的全部来源

* [出版社全文](https://www.nature.com/articles/s41514-026-00467-6)：Introduction、Results、Discussion、Methods、Data availability、Competing interests和附件列表。
* [Table 1](https://www.nature.com/articles/s41514-026-00467-6/tables/1)：Variable、Mean (SD) or n (%)。
* [Table 2](https://www.nature.com/articles/s41514-026-00467-6/tables/2)：Predictor、Level，16th/50th/78th各自的β、95% CI和p-value；表下注释a–d。本实现冻结BMI三个分位与平均握力第16分位的β和区间。
* [Table 3](https://www.nature.com/articles/s41514-026-00467-6/tables/3)：Predictor、Q25、Q75、IQR，以及每个分位的β、βIQR。用于固定参照和独立印出例子。
* [唯一补充PDF](https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00467-6/MediaObjects/41514_2026_467_MOESM1_ESM.pdf)：29页全部打开。Supplementary Table1（pp.1–9）为Predictors列表；Table2（p.11）列Step、Model、Parameters / Specifications；Table3（p.19）列n、Min (%)、Max (%)、Mean、SD；Table4（p.17）列Test set、Statistics、Estimate、Lower limit、Upper limit。Table4在文件中先于Table3出现。
* Supplementary Figures1–17：流程、模型性能、排名区间、校准、缺失模式、特征稳定性、交互曲线、R包清单；Figures13–17另外渲染图像核对，未见隐藏的数值系数表或研究仓库URL。
* [CLSA Data access](https://www.clsa-elcv.ca/data-access/)及正文链接的[CLSA主页](https://www.clsa-elcv.ca/)：个体数据需要申请；本技能不下载个体数据。未有GitHub、Zenodo、OSF等专用研究代码/数据发布链接。
* [Europe PMC文章记录](https://europepmc.org/article/MED/43073376)：通过其REST接口核对出版类型、作者、年份与卷期。全文已经从出版社读到，不需借用其他版本。

## 原文内部差异与处理

表2与表3BMI第50分位β分别−0.0039和−0.0036，第78分位−0.0044和−0.0039。合并症计数第78分位分别−0.0042和−0.0050；白蛋白第50分位0.0008和0.0012；水果第78分位0.0077和0.0064。正文Scaled effect sizes部分的合并症例子沿用表3。不能据此从一个表补另一个表；完整记录但仅实现合同指定的BMI及握力。

表2脚注c把握力第78分位交互称作physical activity × baseline gait speed，脚注d把animal fluency交互称作physical activity × age；正文描述分别是握力/认知与基线步速交互。由于完整交互权重均不在表中，不实现这些项，也不替作者订正脚注后猜测计算。

正文关于教育与收入的概述为79%、22.2%，表1为80.0%、23.8%；本技能不使用这些人口学比例。正文缺失阈值为less than 30%，补充文字为less than or equal to 30%；不重新训练，不擅自选择其中一套筛选规则。正文对体力活动与年龄交互的解释和Supplementary Figure13图注也不完全一致；本技能没有计算体力活动目标。

这些不一致不会进入已选择的线性项计算，但会限制对完整模型的可复现性主张。
