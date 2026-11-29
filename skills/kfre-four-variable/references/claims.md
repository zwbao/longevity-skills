# 研究与实现边界

来源：Tangri 等，JAMA 2016;315(2):164–174，doi:10.1001/jama.2015.18202；当前期刊全文与 Supplement。

研究设计：个体参与者数据的多队列荟萃分析，验证既有预测模型并评估地区校准；不是治疗随机试验。部分原始数据来自试验队列，但本研究结论来自观察性的预后模型分析，因此 manifest evidence 为 cohort。

物种：人（human；Homo sapiens），无动物或细胞实验。

全部样本组：本文 31 队列、721,357 人、23,829 肾衰竭事件；北美 16 队列 617,604 人，非北美 15 队列 103,753 人。既往推导队列为加拿大 Ontario 3,449 名转诊 CKD 患者（正文 Introduction），既往外部验证在 British Columbia；这些不应再加进本文总样本。本文没有单独的健康对照组。

Table 1 的队列人数如下，均为本文总体纳入数，不等于每个方程的完整病例数：

| 北美队列 | 人数 | 非北美队列 | 人数 |
| --- | ---: | --- | ---: |
| AASK | 898 | CRIB | 382 |
| ARIC | 722 | GCKD | 3927 |
| BC CKD | 11131 | GLOMMS-1 | 1007 |
| CCF ACR | 4102 | Gonryo | 1088 |
| CCF DIP | 12275 | HUNT | 1060 |
| CRIC | 3099 | Maccabi | 58630 |
| Geisinger | 20720 | MASTERPLAN | 579 |
| ICES-KDT | 100569 | MMKD | 140 |
| KEEP | 16425 | NephroTest | 1317 |
| KPNW | 1486 | NZDCS | 8865 |
| MDRD | 1459 | Okinawa 83 | 1698 |
| Mt Sinai BioMe | 3574 | Okinawa 93 | 15162 |
| Pima Indians | 78 | RENAAL | 1434 |
| REGARDS | 3158 | Severance | 3173 |
| Sunnybrook | 3098 | SRR-CKD | 5291 |
| VA CKD | 434810 | — | — |

eAppendix 1.5：四变量实际有完整数据者 267,479 人（北美 192,621，非北美 74,858）；六变量 249,231 人，八变量 40,221 人。四变量 2 年分析 31 队列、5 年 26 队列；八变量分别 16 和 11 队列。缺失数据、事件不足和随访长度影响各分析样本，不能宣传为全部 721,357 人都完成四变量验证。Sunnybrook 与 ICES-KDT 可能有少量重叠，附录估计约 6%，确切人数未知。RENAAL 跨 28 国，按多数参与者所在地区归入非北美。

利益冲突已核对期刊 Conflict of Interest Disclosures：Tangri 披露 Takeda 酬金及 Takeda/Otsuka 顾问关系；Levey、Coresh、Inker 披露 GFR 估算相关待审专利，Levey 亦负责 CKD-EPI。Coresh 有 NKF/KDIGO 资助。Chodick 披露 Amgen、Merck、AstraZeneca、ZS Pharma 资助，Hospira、NxStage、Relypsa 咨询及 Bayer 安全监测工作；Elley 披露糖尿病学会资助；Evans 披露 Amgen 演讲报酬；Garg 披露 Astellas 资助；Inker 披露 Pharmalink AB、Otsuka、Gilead 资助。Kovesdy 披露 Abbott、Amgen、NPS、sanofi-aventis、ZS Pharma、Relypsa 报酬，NIH/Abbvie/Amgen/OPKO/Shire 资助及 UpToDate 版税；Heerspink 披露 AstraZeneca 资助及 Astellas、Boehringer Ingelheim、Janssen、Abbvie、ZS-Pharma 机构酬金；Marks 披露苏格兰公共及基金资助；Navaneethan 披露 Boehringer-Ingelheim、Abbvi 裁定委员会报酬。不能概括为“无利益冲突”。

资助：协调中心由 NKF（其来源包括 AbbVie、Amgen、Merck）和 NIDDK 资助；各队列政府、基金会与产业来源列在 eAppendix 4。期刊声明资助者未参与研究设计、实施、分析、论文准备或发表决定。未见本文披露专门针对 KFRE 的专利。

| 论文声称什么 | 补充材料实际有什么 | 本地实现实际算什么 | 同名或相关方法的区别 |
| --- | --- | --- | --- |
| 四变量模型在多个地区有较好的区分度 | eTables 2、5 提供原始/pooled C 统计量和差值；eTables 8、9 比较嵌套模型 | 只计算一个人的两个时间窗概率，不重算 C 统计量 | 不是 eGFR 估算方程，也不是 CKD 诊断工具 |
| 非北美部分队列需要再校准 | eAppendix 2 印出分地区 S0；eTable 10 为 Brier score | 北美选 Original，非北美选加粗的区域校准原始方程 | 不使用 pooled 或北美再校准行，不以族裔替代地区 |
| 八变量在有完整数据的部分队列有增量价值 | 第 10 页完整列出八变量方程，另有六变量方程 | 本实现限定四变量 | 没有声称额外公式缺失或未发表 |
| 结局是治疗性肾衰竭 | 原文以透析或肾移植定义；附录说明个别队列识别策略不同 | 报告保留治疗性结局定义与可及性限制 | 不能等同未经治疗的生理性肾衰竭或死亡 |
| Cox 方程未显式考虑死亡竞争风险 | 第 11 页比较两队列的分组平均风险 | 不推算个人竞争风险，也不用分组平均替换个人输入 | 分组表无完整输入，不能作个人绝对风险复现 |
| 标准 STATA 程序统一分析各队列 | eAppendix 1 描述程序与输出矩阵，无代码下载链接 | 标准库重新实现印出公式 | QxMD 为临床计算器链接，不是本论文发布的源码；本实现不从其输出拟合常数 |

当前期刊正文注明 2016-01-25 更正版本；补充 eTable 2 的总体差值与正文比较段落数字并不完全相同。它们是研究性能统计，本技能未将这些值用于计算或混合为个人结果。
