# 产品合同与可行性

1. 用户提供已确诊糖尿病的确认、目标分组，以及当前与比较资料的年龄、性别、吸烟状态；HRS模式还需要BMI和教育程度。
2. 技能自带从论文补充表S11–S12抄录的OR，运行不下载研究数据，也不要求用户提供作者训练数据。
3. 报告只给同一分组、未比较协变量完全相同时的条件相对优势比及单项分解；没有截距，不能计算绝对概率，没有协方差，不能计算组合置信区间。

这是流水线已授权的实施范围，无需另一次合同审批。方法名为 diabetes-transfer-relative-odds。

## 材料核查（2026-11-30）

已读 [v1论文页面](https://www.medrxiv.org/content/10.64898/2026.11.24.26368865v1)、
[11页全文](https://www.medrxiv.org/content/10.64898/2026.11.24.26368865v1.full.pdf)、
[补充材料页](https://www.medrxiv.org/content/10.64898/2026.11.24.26368865v1.supplementary-material)列出的唯一附件
[368865_file02.pdf，10页](https://www.medrxiv.org/content/medrxiv/early/2026/11/25/2026.11.24.26368865/DC1/embed/media-1.pdf?download=true)。
直接下载遇403，全文与补充PDF通过Jina的公开页面文本转换读取，未将整篇或缓存文件复制进仓库。
附件包含S1–S12，没有单独列出的Appendix/eMethods或第二个附件。

已克隆并核查 [作者代码](https://github.com/Xuzhi-Wang/Diabetes-Transfer-Learning)，
commit `62c5ab95f29284facf14a503047d36c54db6dc6b`：README、Cross_Country 与 Within-Country_RAND-HRS 下
01_setup_and_detection.r、02_evaluation_hpc.r、03_coefficient_inference.r，以及Figures/Figure3.r。
仓库未提交清洗脚本、清洗后数据、拟合对象或输出xlsx；不把训练代码输出路径当作已发布模型。

S11与S12均有 Target cohort、Source combination、Predictor、OR、95% CI、Significant 列。
所需年龄、Female、Ever Smoked（S11）及年龄、Female、Smoking: Former/Never、BMI、四个Education虚拟变量（S12）均印在OR列。
S11为第9页，S12为第10页。连续年龄按年，BMI按kg/m²；S12的吸烟参照Current、教育参照Less_HS，由01脚本确认。
本技能没有需要插补、训练或推算的常数。模型取印出的OR，`beta = ln(OR)`只是精确尺度变换，不是反推更精确系数。

## 计算

同一目标模型、结局及其余变量相同时：

`OR(current versus reference) = exp(sum_j(log(OR_j) * (x_j - r_j)))`。

HRS吸烟和教育采用虚拟变量，不能将整数代码当线性数量。
Gateway将目前及既往吸烟合为Ever Smoked。双方的年龄、性别、吸烟均须明确；HRS的BMI及教育也须明确。
不设默认年龄或“健康参照人”。参考资料由用户指定；测试中的65岁/30 BMI只是单项单位差的锚点，并非论文患者。
其他项相同则代数抵消，不需要知道其测量值，绝不补零。本技能不允许这些项在两份资料间变化：

- Gateway：糖尿病治疗、降压药、医疗保险、PPP社会经济指标。
- HRS：财富、糖尿病治疗类型、Medicare、Medicaid、私人保险。

因此这是公开模型的受限特征对比，不是重新训练的简化模型。S11/S12其余系数虽然印出，未接入个人输入，
尤其PPP构造和财富定义仍有含混之处。不会凭记忆补充经济指标定义、用药定义或货币转换。
个人可取得的单位和输入编码完整，足以计算本合同限定的输出；完整绝对预测不可行。

## 适用性和目标情景

原文Gateway限55岁及以上、已确诊糖尿病；本产品保守对全部模式统一55岁下限。
110岁与BMI 10–80是软件输入防错范围，不是论文验证范围；原文未报告完整年龄上下限，不填写虚假的population范围。
HRS组为美国自报族裔分类，不能推断用户类别或把Other泛化为中国人。
资料比较允许年龄与性别不同；目标情景只允许BMI和目前→既往吸烟，不能抹去历史或设定开始吸烟。
变化不具有因果意义；横断面模型不估计同一个人随时间的变化。

`levers.json`对连续项给出当前OR对输入的导数 `OR * log(OR_per_unit)`；对类别给出各类别代入结果。
保持reference不变，逐项和全部目标代入均输出OR、OR差、相对当前优势倍数。
即使未指定targets，也输出当前值与敏感度。错误时删除旧levers，写problems并退出3。

## 复现范围

先于实现编写 `tests/test_manifest.py`：S11 CHARLS的年龄0.987、Female 1.643、Ever Smoked 1.023；
S12 White的Former 0.530、Never 0.471、BMI 0.997。
这些是论文印出的单项效应，测试单位/类别对比和编码；并非独立的完整患者预测示例。
绝对误差1e-12仅约束程序浮点运算，不声称论文三位舍入OR具有该精度。
查遍正文、S1–S12、代码后未发现完整个人输入对应的预测表或算例。
预印本一律draft，且仍保留这两个单项核对例；不把恒等变换包装成临床验证。
组合OR会累计舍入误差，值为1.000可能只是舍入；不根据舍入后的CI重判显著性。

## 原始数据入口的核查范围

论文列出的数据入口均已访问：

| 数据源 | 入口 | 本次结果 |
|---|---|---|
| MHAS | https://www.mhasweb.org/DataProducts/Home.aspx | 数据目录及注册入口；未下载微观数据 |
| LASI | https://www.iipsindia.ac.in/content/LASI-data | 数据访问说明；未下载微观数据 |
| CHARLS | https://charls.charlsdata.com/pages/data/111/en.html | 各波次及harmonized入口；未下载 |
| ELSA | https://beta.ukdataservice.ac.uk/ | 重定向UK Data Service；未注册下载 |
| KLoSA | https://survey.keis.or.kr/eng/klosa/klosa01.jsp | 多次访问超时，未读到数据文件 |
| HAALSI | https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/TW84UI | 直链及DOI入口不可访问，未读到数据文件 |
| SHARE | https://share-eric.eu/data/become-a-user | 个人注册与数据使用条款；未下载 |
| RAND HRS | https://hrsdata.isr.umich.edu/data-products/rand | 数据产品列表，下载需注册；未下载 |

这些不是本文发布的系数补充文件。没有声称读过受注册限制的原始数据，也未重建训练数据或跑完整队列。
本技能只需已经逐项打开的S11/S12系数及代码编码，未访问的数据不用于计算。
