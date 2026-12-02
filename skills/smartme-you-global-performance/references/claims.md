# 证据核对

研究设计：原创人群横断面观察研究，比较认知未受损老年人与帕金森病相关认知受损者，
并做认知游戏表现、MMSE及静息脑电的关联分析；不是随机干预或纵向预测研究。
出版社标注ORIGINAL ARTICLE；Europe PMC记录PMID 42477234的出版类型为Journal Article。
作者Del Percio 等，期刊GeroScience，在线发表2026-07-20，卷期年记2026。

全部样本组：健康组34人；PDCD组68人，包括PDMCI 41人和PDD 27人，总计102人。
正文主要分析首次院内测试。补充表S2–S7的匹配子组为健康25人、PDCD 28人；
补充表S14–S19的首次居家测试子组为健康18人、PDCD 49人。
这些子组来自原样本，不是独立外部验证队列，不与102相加。
患者纳入年龄55–90岁；所有PD患者在长期多巴胺能治疗ON状态接受检查。

物种：人（human；原文参与者称Healthy、PDCD participants）。没有动物或体外实验。

利益冲突：Competing interests原文为“The authors declare no competing interests.”
作者单位包括Sentech S.R.L、Sogetel S.R.L及Consortium GARR；
贡献声明将部分这些作者列于平台软件、资源与方法工作，不能把它称为与平台开发无关的独立验证。
致谢列出意大利卫生部Ricerca Corrente、PREDICT-NEURODEGEN、欧盟NextGenerationEU、
eBRAIN-Health及意大利大学部门项目等支持。Giacomo Russo、Andrea Rosati和Vittorio Luigi Diana
还获得Regione Lazio的TELEMAIA项目部分支持（F89J23001180007）。Funding段另列Sapienza
通过CRUI-CARE提供开放获取费用。论文未在利益冲突声明中列出产品专利利益。

| 论文声称什么 | 补充表里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| 总体正确率和反应时分别为七项任务的平均 | S11有两组逐任务均值；正文表3有总体均值，可核对平均规则 | 未链接本研究公开源码；本技能自行实现两次等权平均 | 不用其他认知游戏或反应速度测试替代 |
| 游戏表现与MMSE和脑电活动相关 | S6/S7/S9/S10/S18/S19是标准化β、t、p；无完整个人预测方程 | 不实现由游戏反推MMSE、由EEG预测游戏或诊断的模型 | eLORETA是独立的脑电源估计工具，不是游戏评分程序 |
| 可区分健康与PDCD | S4/S12/S16为分类性能；不是个人疾病风险或诊断切点 | 不输出患病概率或正常/异常分类 | 表S1的mindLAMP、MyCognition等是比较背景，不混入本方法 |
| 有居家监测用途 | S14–S19分析首次居家测试子组，未验证长期轨迹阈值 | 只处理一轮完整记录 | 不把平台演示视频当作可复现的测量设备 |

## 已打开的材料与字段

核查日期：2026-12-03。机器没有用户指定的图书馆缓存。
出版社HTML全文直接下载后读取，正文表1–7逐个打开；没有只凭摘要提取。
唯一补充下载为ESM 1 DOCX（11357_2026_2417_MOESM1_ESM.docx），
读取全部段落、表格并查看嵌入图像（表S20是图像而不是可提取文本表）。
下载原件、提取文本和图片仅保留在临时目录，没有复制进仓库。

| 文件内定位 | 实际列名或内容 |
|---|---|
| 正文表1 | Demographic and clinical data / Healthy / PDCD / Statistical analyses |
| 正文表2 | Neuropsychological scores / Cut-off of abnormality / Healthy / PDCD / ANCOVA |
| 正文表3 | Global SmartMe&You performance / Healthy / PDCD / Rank transformation ANCOVA；Accuracy (%)、Reaction time (ms) |
| 正文表4、5 | Groups / performance或rsEEG markers / Specificity (%) / Sensitivity (%) / Accuracy (%) / AUROC；表5另有CI (95%) |
| 正文表6、7 | Predictor / Dependent variable / β standardized / t / p；不含截距或非标准化系数 |
| S1 | Assessment Tool / Target Population / Components Tasks / Administration / Feasibility / Validity vs. Standard Tests / Classification Accuracy / Biomarker Associations / Key References |
| S2、S14 | Demographic and clinical data / Healthy / PDCD / Statistical analyses |
| S3、S15 | Global SmartMe&You performance / Healthy / PDCD / Rank transformation ANOVA |
| S4、S5、S8、S16、S17 | Groups / performance或rsEEG markers / Specificity / Sensitivity / Accuracy / AUROC / CI |
| S6、S7、S9、S10、S18、S19 | Predictor / Dependent variable / β standardized / t / p |
| S11 | Task / Accuracy、Reaction time (ms) / Healthy / PDCD / Rank transformation ANCOVA；七项任务均值及SE |
| S12 | Task / Accuracy、Reaction time (ms) / Specificity / Sensitivity / Accuracy / AUROC / CI |
| S13 | Cognitive constructs / Healthy / PDCD / ANCOVA；组层面的执行功能、注意与抑制反应时差值比例 |
| S20（图像） | Predictor: Demographic markers / Dependent variable: Global SmartMe&You performance / β standardized / t / p；Age、Education、Sex |
| 图S1–S13 | 总体散点、ROC、EEG组图和关联散点；没有逐人七项输入配对输出的数值标注 |

正文Data Availability：数据由通讯作者依合理请求提供。未列出公开个体数据附件；
全文和补充文件没有本研究GitHub/Zenodo/OSF代码或数据包链接，故无可克隆的作者代码仓库。
smartme.cloud.garr.it是研究数据平台，不冒充开放个体数据集。

## 原文内部差异与处理

- 方法段称只分析初次院内数据，但结论与补充材料S14–S19同时报告首次居家测试结果。
  报告将二者分开，不说已经验证长期认知下降监测。
- 正文方法段与S11的任务2、4、5、6名称不完全一致；本实现始终使用1–7编号，
  不因名称重新排列输入，也不声称可重建每项刺激参数。
- 摘要说overall accuracy超过90%；表4实际分类Accuracy为86.3%，AUROC为0.920。
  二者不是同一指标，不将摘要的90%当作个人诊断能力。
- 表1年龄为健康68.7岁、PDCD 73.6岁；正文一处写Healthy > PDCD，与表格相反。
  采用表1实际数据，且不做个人年龄校正。
- 讨论把“lower accuracy and slower reaction time”接在更高表现后，与结果方向不一致；
  采用表6的方向：正确率与MMSE正相关、反应时与MMSE负相关，均不转为个人预测。
- S2列PDCD N=28而M/F为19/7，不自行补出缺少的两人。
- S16叙述反应时AUROC为0.814而表格为0.847；S17叙述与表格也不一致；
  这些分类指标不进入本技能计算。

## 一手来源

- [出版社全文](https://link.springer.com/article/10.1007/s11357-026-02417-2)
- [正文表3](https://link.springer.com/article/10.1007/s11357-026-02417-2/tables/3)
- [完整ESM 1](https://static-content.springer.com/esm/art%3A10.1007%2Fs11357-026-02417-2/MediaObjects/11357_2026_2417_MOESM1_ESM.docx)
- [Europe PMC记录](https://europepmc.org/article/MED/42477234)

原文为[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本技能的中文说明和实现为改写，
参考数值及引文归属Del Percio等原作者；不是原研究团队发布的软件。
