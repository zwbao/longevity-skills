# 产品合同与可行性核对

1. 用户提供同一次采血的 CRP、中性粒细胞绝对计数、淋巴细胞绝对计数及其单位；年龄和性别可选。
2. 技能预先核对公开全文、补充PDF及作者网页，将所需公式和切点固化在脚本中，运行时不下载队列、不要求用户找参考文件。
3. 报告只给 NLR、IBI 和探索性高低分组；用户指定目标时只做代数情景比较，不推算 FI、B3、DunedinPACE、寿命或治疗效果。

本流水线请求已授权上述 IBI 范围的实现。可行性核对先于测试和计算代码：所需公式、单位和分组切点均有明确出处，没有需要推定或拟合的模型常数。

## 方法与出处

Wang 等，npj Aging **12**, 163 (2026)，DOI: [10.1038/s41514-026-00459-6](https://www.nature.com/articles/s41514-026-00459-6)。在线发表日期为2026-07-30，与卷期年一致。文章与补充材料标注 CC BY 4.0；本文件是中文方法摘要，非原文副本。

| 计算要素 | 原文定位 | 实现 |
|---|---|---|
| IBI 公式及 CRP 单位 | Methods → Inflammatory burden index (IBI)：`IBI = CRP (mg/L) × (neutrophil count/lymphocyte count)` | 先将 CRP 换为 mg/L，细胞计数换为同一绝对计数单位，然后相乘相除 |
| NLR | 同一公式的括号内 | 中性粒细胞绝对数 / 淋巴细胞绝对数，无量纲 |
| 切点 | Results → Associations of frailty, inflammation, and epigenetic aging；补充PDF第3页 Fig. S3D，图中 `Threshold = 1.496` | `IBI_THRESHOLD = 1.496` |
| 等号归属 | 补充PDF第4页 Fig. S4C：`Low-IBI stratum (IBI < 1.496).`；S4D：`High-IBI stratum (IBI ≥ 1.496).` | 小于为 low，大于或等于为 high |
| 人群年龄下限 | Methods → DunedinPACE | 研究对象≥50岁；年龄不进入公式 |

正文统计方法说回归分析曾标准化变量，但 Fig. S3D 横轴直接标为 IBI，S4C/D 直接给上述 IBI 不等式，正文 IBI 定义明确用 mg/L，作者 FIRE-AI 网页也标 CRP 为 mg/L、细胞数为 ×10⁹/L。本实现逐字采用这个定义，不额外取对数、标准化或将切点乘除10。它复述论文方法，不声称复现了作者内部数据处理；没有从群体中位数反推单位或缩放。

## 打开过的材料（2026-11-30）

- [出版商全文](https://www.nature.com/articles/s41514-026-00459-6)：已读取完整HTML正文、图注、Methods、Data availability、Code availability、利益冲突及补充链接。没有本机订阅缓存目录。检索工具直接打开曾遇到跳转，随后公开HTML下载成功。
- [Table 1](https://www.nature.com/articles/s41514-026-00459-6/tables/1)：列为 Variables、Total、DunedinPACE≤1、DunedinPACE>1、Statistic、P。IBI 和 FI 是群体中位数与四分位数，无同一个人的 CRP/细胞计数/IBI。
- [Supplementary Information](https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00459-6/MediaObjects/41514_2026_459_MOESM1_ESM.pdf)：页面仅列这一个补充文件，已下载并阅读全文；Fig. S3 另作图像核对。包括 S1 纳排流程、S2 FI–IBI 相关、S3 非线性与切点、S4 分层回归、S5 中介、S6 BLUE模块MR、S7 通路/转录因子、S8 网络药理，以及 File S1 的49项FI定义。File S1列为 Variable、Scoring，不是IBI患者示例表。没有另列的 xlsx、Appendix、eMethods、Zenodo、OSF 或 GitHub 链接。
- [作者 FIRE-AI 网页](https://tianwangwangwang.shinyapps.io/frailty-analyzer/)：已读取启动后的HTML界面及方法说明，确认 mg/L、×10⁹/L 和1.496切点。网页默认 CRP=2.5、中性粒细胞=4.5、淋巴细胞=1.8，未打印对应的论文计算输出。本地没有提交个人数据、执行远程分析、逆向拟合或宣称网页服务复现。网页不是源代码仓库。
- [GSE236927](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE236927&targ=self&form=text&view=full)：已读取 GEO 原始文本记录，确认 PBMC 微阵列及88名有FI结局的女性样本。它是原始转录组研究的数据记录，不提供本文 IBI 个人算例或冻结的 B3 标准化常数。
- [GSE289417](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE289417&targ=self&form=text&view=full)：已读取 GEO 原始文本记录，确认为小鼠骨髓数据；列有 GSE289417_RAW.tar。未下载该原始单细胞大包，也未运行组学复分析；它不参与本技能计算。
- [NHANES](https://www.cdc.gov/nchs/nhanes/) 与 [HRS data products](https://hrs.isr.umich.edu/data-products)：已打开正文列出的数据入口。没有下载个体队列或HRS受限/需注册数据，没有把源队列当作论文冻结分析数据。全文亦命名 IEU OpenGWAS、EBI、KEGG、MSigDB、DGIdb 等来源，但不提供本研究可下载的分析成品或具体GWAS accession清单。这些组学/网络分析不参与 IBI 公式；未声称逐一下载其数据库。
- Code availability：作者代码仅按合理请求提供，正文无可克隆仓库。本次未联系作者。

全文、原始PDF和临时抓取材料仅用于核对，未复制进仓库。

## 为什么仍是 draft

此前仓库登记的自动审核记录曾质疑切点推导中mg/L与mg/dL的尺度。本文及网页的印刷单位足以实现字面公式，但没有作者分析代码或完整个体示例可验证实际推导尺度。此疑点没有被解决，已同时写入论文卡片、个人结果、输出标签和验证缺口；本地分组只复述印刷定义，不当作经过验证的个人判定。IBI公式是本文引用的既有指标，不宣称本文原创该公式。

没有找到同时印出某个人三项化验输入和其 IBI 输出的完整例子。Table 1 的群体汇总不能相乘相除充作个人例子；Fig. S3D 的群体拟合斜率缺少完整预测方程，也不输出 IBI；S4 只提供分组规则。作者网页默认输入并没有对应的论文打印输出。

`tests/test_manifest.py::test_printed_s4_boundary` 首先写成，核对已印出的1.496和等号归属，但不把切点常数自我对照称作模型复现。其他测试用明确标为合成的输入检查正文代数、单位等价、错误输入、报告和目标情景；期望值直接来自公式的独立算术表达式，不从被测脚本抄输出。没有声称这些合成输入是论文算例。`validation.status` 和 `inputs_status` 均为 `draft`。

## 操作约定与边界

- 量纲：NLR无量纲，所以本技能的IBI输出沿用CRP的mg/L。mg/dL→mg/L乘10，μg/mL→mg/L乘1；10³/μL→10⁹/L乘1，/μL→10⁹/L乘0.001，均为精确单位换算。
- 计数仅接受绝对值；虽然同一次计数的两种百分比之比有代数等价性，本接口不接收百分比，避免混用分子分母类型。
- CRP 0–1000 mg/L、中性粒细胞0–300、淋巴细胞0.001–300（10⁹/L），年龄0–120岁，是宽松软件输入检查范围，不是论文纳排条件、正常区间或新的分层切点。超出范围或小于检出限的文本返回问题，不插补、不截断。淋巴细胞下限避免除零与不稳定的近零输入。
- `--targets` 只接受三项化验的部分或全部目标，禁止未知目标键，单位和范围与当前值相同。公式敏感度来自直接微分：对CRP为N/L，对N为CRP/L，对L为−CRP×N/L²。分组是不连续的，所以不计算“分组梯度”。每项目标和共同目标均重新使用同一公式；不据此生成用药或细胞计数调整建议。
- 不实现 B3：虽然三个基因和平均公式已印出，参考均值、标准差以及最后一次重标准化常数未作为冻结参数发表；本技能也未用原始队列重建这些常数。不实现 DunedinPACE 或回归预测：本文并非该时钟的完整参数来源，相关斜率不是个人年龄公式。不实现 FI：不扩大用户本次指定的 IBI 范围。

边界：IBI 及其分层仅用于探索性描述，不能诊断衰弱、推算生物年龄或个人衰老速度，也不能据此决定开始、停止或调整药物。
