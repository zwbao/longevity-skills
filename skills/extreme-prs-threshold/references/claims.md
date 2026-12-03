# 证据核对

核查日期：2026-12-04。Ward 等，medRxiv，2026，DOI 10.64898/2026.09.08.26362504，
2026-09-09 发布的 v1。PubMed PMID 42818907 标为 Preprint；不是同行评审定稿。

## 研究设计、全部样本与声明

- 设计：ADSP Release 5 人类病例对照资料中的探索性阈值选择与规则推导；
  同一资料中扫描大量配置、选择高病例比例切点，没有独立前瞻验证组。
  ADNI 是 ADSP 包含的来源之一，不能再当作独立外部验证。
- 摘要与 Target cohorts and Sample Selection 报告11,200病例、19,321对照，共30,521人。
  方法明确将 MCI 与 AD 合并为病例；这与摘要单称 AD 病例的表述不同。
- 后续 Cohort Composition and Demographics 与表2给出实际四祖源分析集：
  AFR 1,260病例/2,133对照（3,393）；AMR 1,304/1,908（3,212）；
  EAS 1,018/1,271（2,289）；EUR 4,392/8,840（13,232）。
  表2合计7,974病例、14,152对照，共22,126人。不能把摘要人数当作四组最终分析人数。
- 来源 GWAS：Kunkle 2019 为35,274病例/59,163对照（94,437）；
  Jansen 2019 为71,880/383,378（455,258）；Bellenguez 2022 为111,326/677,663（788,989）。
  后两者含代理表型，三者主要为欧洲祖源。它们是上游训练资料，不是本研究独立验证。
  正文另比较可能重叠/不重叠子组，报告部分分布偏移；未据此建立独立验证队列。
- 最低年龄：末次联系65岁；缺 APOE、年龄、性别或种族注释等者被排除。
  通过祖源推断及样本量筛选后仅分析四组；不扩展到未报告的祖源。
- 物种：人（human / Homo sapiens）。本研究没有动物或细胞实验。
- 利益冲突：Author Disclosures 声明无。Acknowledgements 列出 NIH/NIA、ADSP 各队列支持，
  ADNI 等来源队列同时接受多家企业支持；不能将作者无利益冲突改写成全部数据来源无企业资助。

## 已打开的来源与附件

1. [medRxiv 文章页](https://www.medrxiv.org/content/10.64898/2026.09.08.26362504v1)
   与全文入口直接请求遇到 Cloudflare 验证；通过其补充页、来源 XML 的文本转换读取条目。
2. [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13622773/) 的公开文本转换，及
   [Europe PMC fullTextXML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622773/fullTextXML)
   已读取完整正文、表1–3、图1–3图注、参考文献、数据声明和补充链接。
   主计算的所有切点与配置直接核对 XML 表3；等号核对图2图注。
3. [medRxiv 补充页](https://www.medrxiv.org/content/10.64898/2026.09.08.26362504v1.supplementary-material)
   只列一个 Supplementary Tables 工作簿（页面旧文件标识362504_file02.xlsx，实际链接 media-1.xlsx）。
   [该工作簿](https://www.medrxiv.org/content/medrxiv/early/2026/09/09/2026.09.08.26362504/DC1/embed/media-1.xlsx?download=true)
   先经 web-access 的 Jina 文本转换完整打开全部三个工作表。
   medRxiv 原始二进制下载和 PMC 附件入口受站点验证限制；
   [Europe PMC supplementaryFiles](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622773/supplementaryFiles)
   首次超时，重试后成功取得压缩包，含唯一工作簿及三个主文插图的不同图像格式。
   随后直接解析原始 xlsx 内全部三个工作表的 XML 与共享字符串，核对列名和问题标签。
   工作簿 SHA256：`d76ec3ccf04a4e71107a397769bd1a08b19189a1deacd15dff4e75b9ca87ef22`。
   本技能不依赖 JRip 附件的数值执行。
4. [GenoPred](https://github.com/opain/GenoPred) 已克隆至临时目录并阅读评分代码。
   核查版本278467b944dc9a119d574c8b730cb76e8775627f；这是当前通用工具版本，
   不等于作者本研究执行版本。`Scripts/ref_scoring/ref_scoring.R` 计算各参考祖源尺度；
   `Scripts/target_scoring/target_scoring.R` 应用 `ref_scale`。
   正文没有给出专属阈值扫描/JRip 分析仓库、Zenodo 或 OSF 链接。
5. Data Availability 指向 ADSP/NIAGADS；已打开
   [NIAGADS NG00067 数据集页](https://dss.niagads.org/datasets/ng00067/)。
   本技能没有申请或下载受控的个体基因型，不声称重跑 ADSP。
   [GenoPred 原始方法论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11462442/)
   也已用于核对参考祖源标准化的含义。

没有本机订阅缓存目录。下载和克隆均留在临时目录，未将全文或源附件复制进仓库；
技能仅冻结自身计算所需的表3事实与来源说明。

## 补充工作簿逐表核查

| 工作表名 | 内容及列名 | 核查结果 |
|---|---|---|
| Table S1 ADSP Sample Selection | S1.1：Release Notes Update、ID in VCF、ID in Phenotype File；S1.2：IDs not found in Phenotype Files | 21个更正ID与4个排除ID；不进入个人输入或输出 |
| Tables S2-S5 JRip with APOE | 内部表标题却为 Supplementary Table 1–4，分别EUR、AFR、AMR、EAS；Rule Number、Rule、Number of Cases、Number of Controls、Percent Cases、Odds Ratio compared to Baseline、Expected Number of Cases/Controls、P-value、Total Baseline Cases and Controls（部分表为Total Cases and Controls）、Baseline Cases/Controls、Baseline Percent Cases、Note | 主规则数3/6/1/4；按顺序首个匹配生效。另有标为待删的EUR no WES与EUR no ADGC探索规则 |
| Tables S6-S9 JRip no APOE | 内部表标题为 Supplementary Table 5–8，分别EUR、AFR、AMR、EAS；列同上（Expected number of Cases大小写有变化） | 主规则数9/3/1/1；存在模型标签拼写异常，见合同。无连续个人预测概率公式 |

补充表工作表标签与内部表号、正文引用存在错位，所以这里同时保留两种定位。
其所谓 Odds Ratio 列在若干行实际上接近病例比例之比，例如 EUR 含APOE第一条
57.53/44.5133约为1.29，而不是赔率之比；本技能不将这些数当作个人 OR。

## 声称、公开材料与计算范围

| 论文声称什么 | 表格实际有什么 | 公开代码实际算什么 | 同名或相关的其他项目 |
|---|---|---|---|
| 极端PRS与病例富集关联，部分非ε4携带者也可出现 | 表3：四组配置、切点、病例/对照计数、双倍型分布、年龄及统计检验；无个体绝对风险校准函数 | GenoPred生成和参考标准化PRS；本技能仅实现表3比较 | 商业AD PRS或其他GWAS/算法的z分数不能互换 |
| AFR和EUR极端组没有观察到对照 | 表3分别12/0与42/0；AMR为11/1，EAS为12/1 | 未用受控个体数据重算计数；不会输出100%患病概率 | 不是APP/PSEN1/PSEN2等单基因诊断 |
| JRip组合PRS、APOE和性别可进一步分组 | 附件提供顺序规则，但部分标签歧义及未解释模型编号仍需澄清 | 通用上游评分仓库不是本论文JRip训练或规则映射实现 | 不拿WEKA默认设置重新训练，替代作者印出的规则 |
| 可用于进一步研究的筛选 | 讨论部分要求独立、前瞻复核；两位极端PRS对照有具体分数与切点 | 两个印刷示例仅验证阈值分类 | 不把年龄、药物或体检结果加入遗传规则改变分类 |

个人报告统一保留预印本、MCI合并、配置一致性和非概率边界；validation.status 为 draft。
