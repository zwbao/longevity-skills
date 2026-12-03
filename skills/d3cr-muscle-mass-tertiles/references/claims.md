# 来源与证据核对

论文：Banack 等，2026，The Journals of Gerontology: Series A，81(10)，glag200。
DOI：10.1093/gerona/glag200。卷期年与在线年均为 2026。

- 设计：原创人体横断面分析。参与者来自 WHI，不代表本文是纵向预测研究或随机试验的干预效应分析。
- 全部研究样本：2382 名 WHI 绝经后女性，三分位各 794 人，年龄 74.9–101.5 岁，平均 84.5 岁。
  无独立病例/对照或外部验证集；不同体能测量的非缺失样本不同（表 2：握力 2194，SPPB 1800 等）。
  WHI 原始 161808 人和引言所引 MrOS/SOMMA 并非本文分析样本。
- 物种：人（human）。引言引用的动物方法学文献不是本文实验。
- 利益冲突：Conflicts of interest 为 “None declared.”。
  Funding 为 NIH/NHLBI 对 WHI 的资助及 NCI 对 Ms. LILAC 的资助。

| 论文声称什么 | 正文/补充材料实际有什么 | 代码实际算什么 | 同名或相关方法区别 |
|---|---|---|---|
| 相对肌肉量与体能及功能受限相关 | 表 1、3、S2 明确相对量三分位；表 2 为体能描述 | 本技能计算质量比及表 1 组别；论文未链接公开分析代码 | 不是握力、SPPB 或肌少症诊断评分 |
| 绝对与相对肌肉量分别分析 | S1 明确绝对量切点；表 4 两列分别报告 PR | 独立计算两组分档，不合成条件 | DXA/BIA 瘦体重不能替代 D3Cr 肌肉量 |
| 自报功能受限在人群中关联 | 表 4、S3–S5 为组间 PR 与置信区间 | 不算个体风险或可改变目标的获益 | 原始尿样的 D3Cr 稀释算法见引用文献，本工具不实现 |

## 实际打开的材料

- [出版社文章页](https://academic.oup.com/biomedgerontology/article/81/10/glag200/8763687)：尝试打开，受到访问挑战。
- [出版社 PDF](https://academic.oup.com/biomedgerontology/advance-article-pdf/doi/10.1093/gerona/glag200/70683995/glag200.pdf)：网页工具可读，核对题名、刊期及正文。
- [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13589783/)：已读取；列出一个补充 DOCX。
- [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13589783/fullTextXML)：已下载并解析正文完整表格、方法和后文声明。
- [PMC 补充 DOCX 链接](https://pmc.ncbi.nlm.nih.gov/articles/instance/13589783/bin/glag200_supplementary_data.docx)：直接下载被挑战；
  [Europe PMC supplementaryFiles](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13589783/supplementaryFiles) 成功返回 ZIP，内含唯一文件 `glag200_supplementary_data.docx`，已读全部表格、图形及图注。
- 未发现作者发布的代码、Zenodo、OSF 或开放个体数据链接。WHI 数据须申请和方案审批，未下载，也不声称已复算原始分析。

## 表格和图形清单

| 位置 | 列名或结构 | 用途 |
|---|---|---|
| 正文表 1 | Total；T1 (<0.231)；T2 (≥0.231-<0.277)；T3 (≥0.277)；p-trend | 相对量切点 |
| 正文表 2 | Total；T1；T2；T3；p-trend，握力/平衡/步行/起坐/SPPB | 体能组统计，不做个人预测 |
| 正文表 3 | Total；T1；T2；T3；p-trend，RAND-36/自报受限/久坐 | 相对量表头复核 |
| 正文表 4 | D3Cr muscle mass (kg)；D3Cr muscle mass/kg；六项功能受限的 T1/T2/T3/Per SD increment | PR 背景，不实现个人回归 |
| S1 | T1 (<15.6)；T2 (≥15.6-<18.8)；T3 (≥18.8)；Total；P-trend | 绝对量切点 |
| S2 | Total；T1/T2/T3（相对量）；P-trend；日常活动 Able/Unable | 相对量切点一致 |
| S3 | D3Cr muscle mass (kg)+ weight；D3Cr muscle mass (kg)+ BMI | 调整体重或 BMI 的 PR |
| S4 | D3Cr muscle mass (kg) Model 1/2/3 | 绝对量的协变量敏感性分析 |
| S5 | D3Cr muscle mass/kg M1/M2/M3 | 相对量的协变量敏感性分析 |
| S1-A | 调整后步行时间、单腿平衡、重复起坐、半串联平衡三组均值 | 三分位组图；嵌入 EMF 转路径查看数字 |
| S1-B | 左右手握力调整后三组均值 | EMF 文本已读；非个人示例 |
| S1-C | EPESE SPPB、Look AHEAD SPPB 调整后三组均值 | EMF 文本已读；非个人示例 |

补充目录还写 “Supplementary Figure S1. Additional information on data collection timeline.”，但交付 DOCX 中仅有三张嵌入图，内容为 S1-A、B、C；没有单独时间线图。未假定未交付图含有计算常数。

## 内部不一致及处理

- 摘要 SPPB 为 T1 7.0、T3 7.8；正文结果叙述为 7.0、7.8、8.2；表 2 为 7.2、8.0、8.4。
  不能把这些合并，个人报告不引用或预测 SPPB。补图 S1-C 是另一组调整后均值，不替代表 2。
- 正文表 1 Black/White 总计分别 291/1988；S1 为 356/2010。S1 的分组 Black 之和也与总计不符。
  不修补或推导计数，不让种族计数进入分类公式。
- Methods 明确 modified Poisson regression、PR；摘要及表 4 脚注写 logistic regression，讨论又有 OR 措辞。
  记录术语冲突，不把 PR 当 OR 或个人概率。分档不依赖这些估计。
- S5 标题包含 myocardial infarction，M3 脚注只列 heart failure + diabetes；不据标题猜回归协变量。
- 三分位不等于经过诊断效能验证的阈值；未报告个人预测方程的完整截距和协变量系数，本技能不需要且不重构它们。
