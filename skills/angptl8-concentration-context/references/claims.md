# 研究与材料核查

核查日期：2026-11-30。He 等，Aging Cell 25(8):e70671，2026；同行评议原创研究。
PubMed PMID 42605193 / PMC13478719；期刊标为 Research Article，非综述。
研究设计：人体4C队列观察与预测模型、既有单细胞/空间转录组再分析、小鼠遗传操作与细胞机制实验。
主结论的因果证据来自小鼠/细胞，所以 evidence=animal；个人比较只用人体结果，tier=A draft。
物种：人（Homo sapiens）、小鼠（Mus musculus，C57BL/6J）、培养细胞（小鼠3T3-L1和原代前脂肪/成熟脂肪细胞）。
利益冲突：作者声明无；资助为中国国家自然科学基金82270880、82470907、82400944。

## 样本与实验组

- 4C总体9904人，女性6426；训练6933、内部验证2971；中位随访10年、死亡1441。
  ANGPTL8可用亚组3637人，7:3划分，正文未单独印出亚组训练/验证整数人数，不自行取整。
  Results 3.1 总体年龄23–98岁；不能将该范围或总死亡数当作ANGPTL8亚组专属统计。
- 人脂肪转录组GSE235529为年轻10人、老年10人；GEO记录与README已核对，男女及BMI平衡。
  小鼠肝脏E-MTAB-12579：年轻2只、老年2只雄鼠，筛选后545个肝细胞；
  E-MTAB-12809空间转录组：年轻2只、老年2只。不是4C训练数据。
- 图5：WT与Angptl8敲除同窝对照，4个月入组；组织队列22个月取材、寿命队列跟踪至死亡/人道终点。
  年轻/老年血清各9；生存、体重及器官质量每组10；MRI每组3；肌纤维每组5。
  20个月耐力/转棒/开放场各基因型每组10，转棒/开放场另有4个月WT与KO组各10。
- 图6：年轻WT、老年WT、年轻KO、老年KO四组；qPCR及SASP图注每组10。
  图S3脂肪称重WT/KO每组5；S4肝/脂肪蛋白每组6、原代前脂肪细胞来源每组3、p16/p21定量每组6。
  图S4E/F另有年轻WT、老年WT、老年KO的染色组，图注未明确其独立样本数，不从散点估算。
- 图7：WT、KO、ANGPTL8过表达、过表达加AKT抑制、过表达加mTOR抑制五组信号实验；
  衰老染色P3/P5比较WT、过表达、过表达加AKT抑制；p16/p21每组8、SASP转录每组10。
  图S5B年轻WT/老年WT/老年KO每组3；成熟脂肪细胞WT/KO的SASP每组8、p16/p21每组6；五组信号定量每组8。
  部分图未明确重复单位/样本数，不推算总动物量或合并不同实验。

## 取得与打开的材料

本机没有用户所述订阅缓存目录，未复制缓存或整篇全文进仓库。
已打开[Wiley全文及Supporting Information](https://onlinelibrary.wiley.com/doi/full/10.1111/acel.70671)，
并用[Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13478719/fullTextXML)
和[全部补充文件包](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13478719/supplementaryFiles)核查。
PMC网页遇浏览器检查；Wiley部分附件通过网页工具报cache miss，Europe PMC文件包成功提供全部11份。
PDF逐页渲染查看（每份一页），TIFF转换后查看；xlsx全部工作表解析，docx全部表格打开。

| 期刊附件名（前缀acel70671-sup-） | PMC包文件名 | 实际内容/列名 |
|---|---|---|
| 0001-FigureS1.tif | ACEL-25-e70671-s006.tif | 相关矩阵、LASSO/Boruta特征筛选、特征集合；不是完整模型参数 |
| 0002-FigureS2.pdf | ACEL-25-e70671-s010.pdf | Q1–Q4与FI/METS-VF箱线图，未印四分位浓度端点 |
| 0003-FigureS3.pdf | ACEL-25-e70671-s003.pdf | 小鼠脂肪质量百分比、皮下/内脏脂肪重量 |
| 0004-FigureS4.pdf | ACEL-25-e70671-s001.pdf | 小鼠组织蛋白、前脂肪细胞、p16/p21、SA-β-Gal、CLS及F4/80 |
| 0005-FigureS5.pdf | ACEL-25-e70671-s008.pdf | 免疫共沉淀、通路磷酸化、SASP和细胞衰老实验 |
| 0006-TableS1.xlsx | ACEL-25-e70671-s007.xlsx | Sheet1：变量名列无标题，数值列标题0；缺失比例，无预测参数 |
| 0007-TableS2.docx | ACEL-25-e70671-s004.docx | Gene、Organisms、Primer Sequence 5’ to 3’（Forward、Reverse） |
| 0008-TableS3.xlsx | ACEL-25-e70671-s002.xlsx | Code、HbA1c、FBG、PBG、Creatinine、HDL-C、LDL-C、TC、TG、ALT、AST、GGT、Age、SBP、DBP、Pulse、Weight、BMI、Waistline、Hips、Insulin、Snore、Exercise、ANGPTL8；两位年龄模型参与者 |
| 0009-TableS4.xlsx | ACEL-25-e70671-s011.xlsx | S3列外增加Survival、Sex；两位死亡模型参与者 |
| 0010-TableS5.xlsx | ACEL-25-e70671-s009.xlsx | 七个工作表：MLP结构、两层权重、两层偏置、MLP超参数、XGB超参数；具体列名和缺口见contract.md |
| 0011-TableS6.docx | ACEL-25-e70671-s005.docx | 序号、健康缺陷定义、计分；28项。体力活动按性别最低五分位评分，未给数值端点；本技能不算FI |

正文所引公开数据记录与文件清单均已打开：
[GSE235529](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE235529)（另读README）、
[E-MTAB-12579](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-12579)、
[E-MTAB-12809](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-12809)（后二者以BioStudies API读取完整记录）。
内容是组织RNA测序及样本/处理元数据；未下载大型原始测序数据，不声称重跑转录组分析。
正文用于结构对接的AlphaFold条目Q6UXH0/P31751不参与浓度比较。
正文、附件和Data Availability未列出本研究公开代码仓库，不存在可按本文链接克隆的GitHub项目。

## 证据对应与不一致

| 论文声称什么 | 补充表里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| Results 3.1：超过约250 pg/mL后预测年龄效应增强 | S3有819.12与198的参与者浓度；S5有权重但缺完整输入映射/预处理 | 未提供本文仓库；本地仅作约略位置比较 | MBA8-Clock是本文多变量模型，不等于本技能 |
| Results 3.2：AIMR预测10年死亡 | S4有案例；S5仅XGB超参数，无训练好的树 | 不能实现AIMR推理 | 既往REACTION糖尿病死亡研究不等于本文4C分析 |
| Figure S2：浓度四分位与衰弱/内脏代谢相关 | S6为28缺陷定义；S2没有浓度分位端点 | 不计算个人分位或FI | 其他FI量表不能替代此处定义 |
| 小鼠KO与细胞干预支持ANGPTL8–AKT2–mTOR机制 | S2引物、S3–S5图支持实验结果 | 无人体治疗/剂量算法 | 既往肾小管AKT2研究并非本研究脂肪实验 |

需保留的不一致：正文先称ANGPTL8贡献均为正，后又称低浓度参与者B贡献为负；
图2F/G的部分SHAP归因与正文方向叙述亦不能简单互换，不能把浓度高低等同于个人SHAP符号。
图2D是连续曲线，约250是正文描述而非已标定分类界值；不从曲线另估一个切点。
图3D图注写MBA8-Clock，但图3语境是AIMR；不据图注混用模型。
正文/表S3/图S1的特征集合和表S5的无行名矩阵未建立明确映射。
方法写SVF来自6–8周鼠，部分图7实验为4个月鼠，P3/P5段落又注明22个月供体；
逐实验保留这些限定，不把它们合成一个统一供体年龄。
