# 研究证据与实现边界

研究设计：PREVENT-AD队列内的单次横断面问卷开发及初步心理测量评价，不是随访预测或干预试验。指定版本是El-Khaldi等，medRxiv 2026-09-14 v1，预印本，未经同行评审。

全部样本：问卷发给359人，292人完成，排除2名痴呆者及3名总分统计离群者后分析287人。认知正常CU 192人，MCI 95人；女性198人、男性89人。法语259人（CU 174、MCI 85），英语28人（CU 18、MCI 10）。实际年龄56–90岁。来自加拿大蒙特利尔PREVENT-AD，有AD家族史，主要为受教育程度较高的白人。无独立外部验证组。开发初稿25题，四位语言专家反馈后形成29题。缺测：教育285人、MMSE 198人、RBANS总分195人、RBANS延迟回忆197人、RBANS语言197人、多语情况215人；不把这些子样本当作独立队列。

物种：人（human；Homo sapiens）。本文自身没有动物或细胞实验。

利益冲突：Declaration of Conflicting Interest声明Paolo Vitali收到NovoNordisc、Eisai、Lilly和IntelGenx Corp的咨询费用，其他作者声明无潜在利益冲突。Funding sources还列研究机构、基金会与公共基金支持，并提及PREVENT-AD第一阶段包含Pfizer Canada的不限用途研究资助；不能概括成“所有作者均无利益关系”。

| 论文声称什么 | 补充表或主表实际有什么 | 发布代码实际算什么 | 同名或后续项目 |
|---|---|---|---|
| 寻词困难是多维度的 | Table 2公开29个英文条目和六因子载荷；Supplementary Table 1为法文版本 | 未发现本文公开代码仓库；这里自行实现原始分相加 | 不把ECog的语言子项当成本问卷 |
| 内部一致性较强 | 全样本Cronbach alpha为0.926；Supplementary Figure 2是题间相关矩阵 | 未获取受限个体数据，不重算alpha | 后续期刊版本的alpha/因子结构不用于此技能 |
| 年龄等变量与部分分数有关 | Table 1及Supplementary Table 2为人口学与分数汇总；Supplementary Table 3列F、df、p和部分效应量 | 不把横断面关联当个人预测系数 | 无个人AD风险公式，无已验证临床切点 |
| 法英问卷概念等价 | 法文Supplementary Table 1第26、27项文字重复；英文Table 2的两项不同 | 明确固定英文Table 2，保留29个位置；不私自修订法文量表 | 中文索引是说明性题意，不是已验证中文版本 |
| 六个因子各有条目归属 | Results 3.2中第二因子列表印有第34项，超出29项；Table 2有第24项 | 不计算因子分，不猜测修正；原始总分不受因子归属影响 | 后续期刊版为259名法语受试者及五因子，不可拼接 |

已读来源与表格字段、访问限制及逐项计分复现范围详见[contract.md](contract.md)。样本关联、均值、分布上界均不写成这个人的风险、阈值或预后。摘要与正文均用287人、六因子；Discussion和Supplementary Table 3把年龄关联之一称为普通名词检索，而Results 3.3相应文字用general SWFC，个人报告不据此生成因子结论。
