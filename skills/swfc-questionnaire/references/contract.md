# 产品合同与来源核对

1. 用户提供本人按英文Table 2题序完成的29项回答，参照当前与10年前；每项为Methods 2.2.1的0–5整数，年龄和性别可省略。
2. 技能已核对并固定原文计分、题数与题序，运行离线；不会要求用户下载问卷、全文、补充材料或队列数据。
3. 报告仅输出每项分值和29项等权原始总分；没有疾病概率、临床切点、因子分、标准分、百分位或治疗收益。

本合同依流水线任务直接实施，不另行要求确认。

## 材料可得性

核对对象：DOI 10.64898/2026.09.11.26362870，medRxiv v1，2026-09-14。该机器无用户所述图书馆缓存。以下材料在2026-12-04核对：

| 材料 | 打开结果与用途 |
|---|---|
| [medRxiv文章页](https://www.medrxiv.org/content/10.64898/2026.09.11.26362870v1) | 直接请求受验证页阻挡；通过web-access允许的Jina文本层读取，确认版本、作者和版权声明。 |
| [HTML全文](https://www.medrxiv.org/content/10.64898/2026.09.11.26362870v1.full) | 通过Jina读取Methods、Results、Discussion及声明。HTML文本未保留两张主表的单元格，另读PDF。 |
| [完整PDF](https://www.medrxiv.org/content/medrxiv/early/2026/09/14/2026.09.11.26362870.full.pdf) | 通过Jina的PDF文本提取读取；Table 1在第24页，Table 2在第25–28页，包含完整英文29项与因子载荷。未将PDF复制到仓库。 |
| [Supplementary material页面](https://www.medrxiv.org/content/10.64898/2026.09.11.26362870v1.supplementary-material) | 只有一个文件：Supplementary materials，展示名supplements/362870_file02.docx。 |
| [media-1.docx](https://www.medrxiv.org/content/medrxiv/early/2026/09/14/2026.09.11.26362870/DC1/embed/media-1.docx?download=true) | 直接下载受阻，Jina成功读取九页内容：Supplementary Tables 1–3及Figures 1–3的图题。图像中的频数、相关矩阵和直方图没有用于计算，也未声称复现其图内数值。 |
| [Data/Code页面](https://www.medrxiv.org/content/10.64898/2026.09.11.26362870v1.external-links) | 已读，笼统声明数据在稿件；未列GitHub、Zenodo、OSF或计算代码仓库。 |
| [PREVENT-AD数据仓库](https://registeredpreventad.loris.ca/) | 正文点名的数据源；尝试打开返回Access denied。正文要求合资格研究人员或医生申请授权。未申请账号，未下载个体数据。原始总分计算不需要队列数据。 |
| [PMC13596515](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596515/) / Europe PMC fullTextXML | PMC明确仅存摘要，作者许可不允许存档全文；Europe PMC XML未返回全文。未把摘要当全文。 |
| OpenAlex DOI查询及[PubMed预印本记录](https://pubmed.ncbi.nlm.nih.gov/42780106/) | OpenAlex查询合并指向后续期刊DOI；PubMed/PMC区分了版本。本技能仍固定指定预印本。 |

Chrome CDP依赖检查发现浏览器端口，但代理连接超时；未使用浏览器会话，也未留下自建tab。材料通过公开文本层取得。临时下载在`/tmp`，不纳入仓库。原作版权为all rights reserved；仓库只包含自主编写的计分实现、题意索引和最小计分引文，不重发原版问卷文件。

## 已读表格及字段

- 正文Table 1：CU、MCI、Whole Sample；人数、性别、年龄、教育、SWFC Total Score、MMSE、RBANS各项、多语情况，统计形式为均值、SD及范围。
- 正文Table 2：Item及六个因子列（coping strategies、fluency difficulties and affective impacts、SWFC-related errors、proper noun retrieval difficulties、social impacts、common noun retrieval difficulties）。各题旁为因子载荷；它们不是原始总分的计分权重。
- Supplementary Table 1：29项法文题干、与10年前比较的说明、0–5选项及文字标签。
- Supplementary Table 2：French、English、p-value、Whole Sample；各组人口学、认知及SWFC总分。
- Supplementary Table 3：SWFC Factor、Predictor、F、df、p-value、Partial effect size (η²)。这些是组间关联检验，不能当作个人风险模型的回归系数。
- Supplementary Figures 1–3：分别是选项频数/比例、题间相关矩阵、总分分布；没有可用的完整个人29项作答和对应总分示例。

## 计分常数与实现范围

| 常数或规则 | 来源 | 实现 |
|---|---|---|
| 29项 | Methods 2.2.1；Table 2完整编号1–29 | 所有项均必填，不删第27项，不补0 |
| 0、1、2、3、4、5 | Methods 2.2.1 Instructions；Figure 1图注；Supplementary Table 1 | 从不至总是，统一正向计分，不乘因子载荷 |
| 当前与10年前比较 | Methods 2.2.1 Instructions | 施测版本说明；不改成近期时间窗 |
| 原始总分 | Methods 2.3的total scores、因子内sum of scores；Results 3.1及Table 1的SWFC Total Score | 全29项相加。原文没有另一套总分权重或反向条目。理论上界由29×5得出，仅为算术边界，不标作论文印出的阈值 |

这里的输入是已编码的个人回答，因此复现测试验证的是每项原样保留原文计分方向和数值。并未把样本总分均值24.89或样本范围0–58作为个人判定界限。Methods 2.3中的means指样本汇总，不能把个人总分误算为0–5的均分。

年龄18–120只用于防误填，是软件输入范围，不是论文验证区间。实际样本为56–90岁。性别仅记录背景。所有计分输入单位`1`，无物理单位换算；别名只用于匹配带编号的项目，不把含糊的症状名匹配成多个条目。

## 版本差异与不实现部分

英文Table 2的第26项是社交乐趣减少，第27项是感到被他人冷落。法文Supplementary Table 1的第26、27项重复；本技能选择**完整英文Table 2**作为输入合同，而非猜测法文错误应该如何修订。中文仅为题意提示，没有中文心理测量验证，不能宣称可替代经验证的中文版施测。

Results 3.2的第二因子编号出现34，与29项量表不一致。Table 2另列第24项，但这里不默改正文后计算因子分。标准化因子分还需要参考分布参数；补充表只列关联统计量，没有各因子标准化用的完整均值/SD。该缺口不影响29项原始求和。问卷没有确诊、风险分层、个人结局概率或临床上有意义变化的已验证切点。

PubMed/PMC显示后续期刊版DOI 10.1177/08919887261508001（2026-11-23），其摘要改为259名法语受试者和五因子结构。本技能不替换DOI、不混合该版本结果、不升级预印本验证状态。

## 验证合同

先写`tests/test_manifest.py::test_printed_response_scores`，再写实现。预期值仅来自Methods 2.2.1印出的逐项编码：

> 0=never; 1=rarely, 2=sometimes, 3=frequently, 4=very frequently, 5=always

每档在29个位置逐一验证，整数精确相等。`validation.examples`保留该计分引文、数值及测试定位；`validation.status`仍为`draft`，`gap_zh`以“预印本，未经同行评审”开头。未找到完整个人作答及印出的对应总分，所以不宣称已复现个人总分；未反推、拟合或猜测任何权重。

其余测试验证CSV读取、别名、单位、范围、整数约束、缺项、值冲突的重复项、未知项、文件不存在、旧结果清理、论文卡片和边界措辞。与skillkit一致，值相同的重复行合并，值冲突时停止；每题始终只计一次。正常输入用六档选项循环组成工程夹具，总分只检验加和不变量，不给它捏造“论文预期总分”。

这不是可用于优化目标的风险模型；求助、手势等应对行为也可能计分，不能把压低回答等同于降低健康风险。不提供`--targets`或levers.json。
