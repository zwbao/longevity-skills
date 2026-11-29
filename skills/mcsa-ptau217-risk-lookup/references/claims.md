# 证据核对

Algeciras-Schimnich 等，JAMA Neurology，2026，DOI 10.1001/jamaneurol.2026.4292。在线发表于2026-11-16；本次未见正式卷期，使用在线年。

研究设计：人体纵向队列，原创研究；PubMed/Europe PMC标为Journal Article，正文标为Original Investigation，非随机干预试验。

样本：p-tau217分析中MCSA 1644人（女性804、男性840），ADNI 534人（女性297、男性237）。绝对风险仅在MCSA建立；ADNI用于复核相对关联，不是该绝对风险模型的外部验证。比值分析中MCSA剔除缺Aβ42的6人，余1638人（女性800、男性838），ADNI仍为534人。eTable 1另列无p-tau217、未进入本分析的MCSA 3121人和ADNI 244人，它们不是病例对照组。

物种：人（human，Homo sapiens），本文未做动物或细胞实验。

利益冲突：已核对全文Disclosures。Algeciras-Schimnich参与Roche Diagnostics、Fujirebio Diagnostics、Siemens Healthineers、Beckman Coulter及Eli Lilly顾问委员会和/或收取讲课酬金；Figdore收取Beckman Coulter讲课酬金；Bornhorst收取Roche Diagnostics酬金及Siemens Healthineers差旅资助。Knopman参与Washington University/Hoffmann-La Roche数据安全委员会，参与Biogen、Lilly及USC试验，向Roche、Samus、Third Rock、Alzeca提供无个人报酬咨询，并获NIH资助。Graff-Radford获Eisai、Cognition Therapeutics研究资助，向Open Evidence咨询，获AAN、IMPACT-AD酬金及Alzheimer’s Association差旅支持，任JAMA Neurology副编辑但未参与本文审稿决定。Petersen获Roche、Genentech、Eli Lilly、Novartis、Novo Nordisk、Biogen个人费用，Eisai支持及Oxford University Press、UpToDate、Medscape版税。以上均为研究外关系；其他作者未报冲突。MCSA由NIA及基金会资助；ADNI由NIA和既往公私合作资助（包括Fujirebio等检测企业），正文声明资助方不参与研究设计、分析与发表决定。

| 论文声称什么 | 补充材料实际有什么 | 公开代码/应用实际情况 | 容易混淆的其他方法 |
|---|---|---|---|
| 连续p-tau217联合年龄、性别和APOE估计5/10年进展风险 | eMethods解释条件概率、部分状态信息、20组jackknife与校准；未列完整可执行多状态系数表 | CACR页面可读，说明v2.1应用嵌入最终稿参数；无已发现的公开源码下载。本技能不声称重建其引擎 | Jack等2025年的amyloid PET/Centiloid模型使用不同预测变量与方法，不能借其参数补齐 |
| 风险随浓度和年龄变化 | eTable 7完整列36组输入及4项风险/CI，本实现逐行匹配 | 本地查表只使用冻结数值，无拟合或外部调用 | Buckley等JAMA 2026的跨队列p-tau217 z分数模型不是本文Lumipulse原始浓度模型 |
| p-tau217/Aβ42结果相似 | eTable 9列独立比值风险表，eTable 10列性别/APOE均值条件结果；本技能未实现比值模型 | 在线工具也有独立比值模块，不能当作p-tau217单指标的单位转换 | 诊断淀粉样阳性的阈值或FDA版比值检测不能自动替代研究用v2测定 |
| ADNI重复验证标志物的相对关联 | eTables 5–6为HR，eTables 3–4为转移观察计数；ADNI缺死亡/脱落后痴呆信息 | 不将ADNI的HR换算为绝对概率 | 相对危险比与绝对累计概率不同 |
| 含死亡竞争风险的MCI及痴呆累计概率 | eTables 7–10是模型条件估计；均值条件表不是人口边际g-formula估计 | 查表输出不是当时仍处于某状态的占比，也不是阿尔茨海默病诊断概率 | MCI与痴呆不是互斥可相加的结局 |

## 已打开材料与列名

全部三个补充PDF均成功下载；未遗留未下载补充文件。原文件在临时目录，不复制进仓库。访问方法及失败的备用路径见contract.md。

| 材料 | 位置/实际字段 | 实现使用 |
|---|---|---|
| 正文Table | 队列、年龄、性别、种族/族裔、教育、APOE、BMI、p-tau217、Aβ42、比值、随访 | 限定人群和输入合理性范围 |
| eTable 1 | MCSA/ADNI中有/无p-tau217分组、人数、特征、P值 | 样本可用性，不作为参数 |
| eMethods | out-of-study/partial information、model-based estimated risks、uncertainty、calibration | 明确条件概率及CI意义 |
| eTable 2 | 比值模型MCSA/ADNI特征、人数、P值 | 比值模型样本区别 |
| eTables 3–4 | 来源状态与后续状态转移计数（MCSA含死亡与without dementia状态） | 不转换为风险 |
| eTables 5–6 | 标志物水平、性别、APOE；MCSA clinical progression、ADNI clinical progression、MCSA death的HR/CI | 不转换为连续模型系数 |
| eTable 7（p.14） | Sex and APOE combination；p-tau217 (pg/mL)；Initial age；5-year risk of MCI (%)；5-year risk of dementia (%)；10-year risk of MCI (%)；10-year risk of dementia (%) | 冻结全部36行、每项估计及CI端点 |
| eTable 8（p.15） | p-tau217、Initial age、同四项结局；sex/APOE设为0.511/0.268 | 非个人二元分组，不使用 |
| eTable 9（p.19） | Sex and APOE combination、Ratio、Initial age、同四项结局 | 已读，非本查表范围 |
| eTable 10（p.20） | Ratio、Initial age、同四项结局；sex/APOE均值条件 | 已读，不使用 |
| eFigures 1–9 | 纳入流程、两项标志物分布、比值HR、校准、比值风险曲线及BMI敏感性分析 | 不从曲线估读或拟合常数 |
| Supplement 2 | 协作者名字、学位、单位、地点和贡献/分组字段 | 无计算用途 |
| Supplement 3 | Data、Supporting Documents、Additional Information；Mayo/ADNI申请途径与批准限制 | 未提供可直接下载的原始数据或成品系数 |

主文摘要举例用性别/APOE均值，而eTable 7使用真实二元分组；二者数值不同不构成冲突。本实现只使用eTable 7对应条件，不混用摘要均值示例。置信区间保留原表四舍五入与`<0.5`标记。
