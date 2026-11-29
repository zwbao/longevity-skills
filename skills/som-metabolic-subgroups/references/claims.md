# 论文核查

研究设计：人群观察性多队列研究，Europe PMC出版类型research-article; journal article。虽包含源自STRIP随机试验的数据，本论文整合的主要结论是观察性纵向关联，非随机试验治疗效应。卷期年2026，EClinicalMedicine卷102，文章104339。

全部样本组：SOM训练/轨迹数据8653人，包括ALSPAC 3339（男1540、女1799）、STRIP 740（男373、女367）、YFS 1578（男704、女874）、NFBC66 2996（男1344、女1652）；年龄0–49。UK Biobank 13795人、两次测量、年龄40–79，只投影和结局关联，不用于SOM训练。合计22448人。Supplemental Figure S3另外用未进入纵向分析的横断面子集13495人确定NMR模块，136个NMR量；这是预处理子集，不另加进22448。Figure S4的重复行不是额外独立参与者。性别与各队列人数见正文Table 1。

物种：人（human，Homo sapiens）；无论文自身动物实验。

利益冲突：全文Declaration of interests：“We declare no competing interests.” 资助含Research Council of Finland等，全文Role of funding source声明资助者未参与设计、收集、分析、解读和撰写。

| 论文声称什么 | 补充表实际有什么 | 代码实际算什么 | 同名项目或范围区别 |
|---|---|---|---|
| 存在七类代谢模式 | S2 SOM profiles：DISTRICT、REGION、X、Y及172列年龄块特征，95个原型 | 本技能按一次采样对应的年龄块计算模块加权和及最小平方差投影 | Numero是通用SOM库，不是此论文专用分析仓库 |
| 可向新数据映射 | S1 p3五步操作；S2 Modules：VARBL、MODULE、WEIGHT | 从已有z分数开始，所选年龄块全部输入须齐全 | 不将临床原始浓度、一般参考区间z分数或其他平台标准分数视为等价 |
| 儿童到老年轨迹由多队列重建 | S1 Figures S1–S10、Tables S1–S7；S2描述统计及缺失覆盖 | 不重建轨迹，不重复生成bootstrap或样条 | 多个队列拼接不是所有人从出生随访至老年 |
| 某些组的疾病发生更频繁 | 正文Table 2群体HR；S1 S5患病率、S6发病率、S7随访人数 | 不输出个人风险、HR或诊断 | 组间观察性关联不是改变指标的治疗效应 |

## 全部补充材料清单

Supplemental Data 1（mmc1.pdf，25页）已读取：技术质控p2；外部映射p3；S1队列说明p4–5；S2变量名称/方法p6–8；S3插补指标p9；S4降压药Cochrane汇总p10；S5患病率p11–12；S6发病率p13–14；S7随访p15；S1–S10图p16–25。已视觉检查S4时间重排图，其示例是原始BMI/胆固醇的重排，不是最终SOM投影病例。正文提药物调整时指向S3，但附件目录及内容将降压药综述列为S4；本技能不实现这些药物调整。

Supplemental Data 2（mmc2.xlsx）五张表均已打开并检查全部行：

- Coverage：COHORT、VARBL、AGE.group、MALE、N、N.data、MEDIAN.data、IQR.data、COVER.percent；是覆盖率和描述统计，没有标准化均值/标准差。
- Modules：VARBL、MODULE、WEIGHT；含9个复合模块及单项，152个方法条目，146个去重的测量量。
- SOM profiles：DISTRICT、REGION、X、Y、a.*至e.*；全95行原型及七组标签，172个特征维度。
- Z-scores 3-49 years：SUBGRP、VARBL、N.indiv、N.data、MEAN、MEAN.se、MEAN.lo95、MEAN.hi95；均为组水平汇总，没有个人输入—输出病例。
- Imputation：COHORT、VARBL、MALE、AGE.group、N、N.data、IMPUT.percent；描述插补比例，不是可用于个人插补的完整回归系数。

全文Data sharing列ALSPAC、NFBC、YFS、STRIP和UK Biobank的申请途径，个体资料受访问和伦理条件限制，不是已释放的计算参数。本文及附件没有命名额外研究专用代码/数据归档。通用Numero源码镜像已下载阅读，版本、源码位置和局限记录于contract.md。本技能的冻结数值来自正式补充表，不来自第三方计算器或新闻报道。
