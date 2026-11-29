# 证据审计

- 研究设计：人体观察性调查数据的横断面预测方法比较。源研究是纵向老龄队列，但本文取接近2018的单波次变量与结局，并未预测随访事件。
- 全部样本：Gateway初始28,892人（Table 1/Figure 2）；HRS 4,449、MHAS 3,488、LASI 6,301、CHARLS 2,127、ELSA 269、KLoSA 1,382、HAALSI 509、SHARE 10,367，合计28,892。
  排除结局缺失等处理后建模19,879人。正文Results开头28,892不是摘要19,879的同一处理阶段，不能当成独立验证组。
  RAND HRS初始4,259、完整病例3,926（Figure 2/S6）。Table 2处理前分组Hispanic 939、White 2,007、Black 1,100、Other 208，另5人族裔缺失；不可将处理前组数冒充最终建模人数。
  原文及附件未给最终每个分组的完整样本量表；每次目标集70/30划分，来源集完整参与，重复300次。没有独立外部验证样本。
- 物种：人（human，Homo sapiens）；无动物或细胞实验。
- 利益冲突：全文声明无相关财务或非财务利益；无专项资助，致谢NYU IT高性能计算资源支持。
- 年份作者：Wang 等，medRxiv，2026；v1发布于11月25日，未经同行评审。

| 论文声称什么 | 补充表实际有什么 | 代码实际算什么 | 同名另一个项目 |
|---|---|---|---|
| 不同人口间迁移可改善自报结局预测 | S7/S8来源检测；S9/S10性能比较；无个人概率算例 | 01枚举来源，02重复分层拆分、比较模型；Figure3用AUC比值 | 无需另一个同名模型；glmtrans是上游算法包，不是本研究冻结的拟合模型 |
| Gateway结局为疼痛或视力损害 | S2定义至少一项，S3说明两项结局不插补 | pain+vision构造burden_binary；缺结果排除 | 与糖尿病确诊风险、确诊视网膜病变和肾病风险均不同 |
| RAND HRS结局为自评视力一般或差 | S6给缺失；S12给分组OR | eyesight 1/2→1，3/4/5→0；族裔为组，不是预测变量 | gateway-hrs来自另一套结局和协变量，不能互换 |
| 最优来源模型的分组关联 | S11年龄/Female/Ever Smoked等七项OR；S12十五个非截距项OR | 03完整样本拟合，目标集bootstrap 1000次，来源固定；OR导出排除intercept | OR表不是可直接返回绝对概率的模型文件 |
| 公式展示L1惩罚；正文描述基线和合并模型为ridge | S11/S12仅报告输出，无lambda及拟合对象 | 02的glmtrans未显式指定alpha；03显式alpha=0（ridge）；不能证明性能曲线对应本技能系数 | 本技能不从上游默认参数推断论文意图，不宣称复现其AUC |
| 数字是报告结果而非确定常数真值 | S11/S12多数OR三位小数；边界CI可能印为1.000但Significant为Yes | 格式化造成舍入；无协方差导出文件 | 不将列Significant重算成临床判断 |

## 已打开的全部补充表

S1：原始队列糖尿病状态（Cohort/Sample Size/Diagnosed/No Diagnosed/Missing）。
S2：协调变量（Domain/Variables/Measurement type）。
S3：SHARE缺失（Variable/Missing n,%/Available n,%）。
S4：八队列分类变量（Variable/Category/各队列）。
S5：连续变量（Variable/Summary/各队列）。
S6：HRS缺失（Category/Variable/Missing n,%/Available n,%）。
S7/S8：来源检测（Target/Source/Source loss/Threshold/Loss difference）。
S9/S10：性能（Target/Source combination/No. sources/AUC/Brier/两种ΔAUC及CI）。
S11/S12：系数推断（Target/Source combination/Predictor/OR/95% CI/Significant）。
S11第9页与正文Table 3有重合；本技能统一以补充表为冻结来源。

## 已见差异与限制

- Table 1的SHARE视力数值与S4不一致；未用于本计算。
- Table 1的MHAS年龄均值/SD与S5不一致；未用于本计算。
- Table 2财富脚注留有编辑提示，代码仓库缺清洗脚本；财富不作为本技能可变输入。
- 代码README的R版本4.5.1与正文4.4.2不同；未重新训练。
- Results把性能图称Figure 2，而图本身为Figure 3；Figure 2实际是样本流程。
- SHARE吸烟99.22%缺失、保险82.33%缺失（S3），采用均值/众数插补；对该分组保留显式限制。
- S1 HAALSI诊断人数581与入选Table 1的509属不同筛选阶段；不混用。
- 数值相同的协变量抵消是假设，不表示真实人群没有用药、财富或保险差异。

逐项参数直接存在 `scripts/presets.py`，没有从其他项目借用系数、训练拟合或构造截距。
