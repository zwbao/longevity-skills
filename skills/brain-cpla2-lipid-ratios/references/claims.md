# 来源核查

研究设计：原创人体纵向观察队列，生前年度认知测量关联死后脑脂质组及转录组；不是干预试验。Europe PMC 全文 XML 标记 research-article，PubMed 42585986 对应已发表期刊论文。卷期为 EBioMedicine 131，2026 年 9 月，文章号 106421。

全部样本组：脂质组来自 Religious Orders Study（ROS），全局认知分析 n=191，APOEε4 携带者 78、非携带者 113；AD 病理存在 138、不存在 53。表 S1 原始 197 人，按 PMI、随访次数和末次访视距死亡时间筛选；情景记忆、语义记忆、工作记忆、知觉速度、视空间分别为 180、177、189、160、163 人。表 S6 限制为至少四次访视后分别为 189、177、174、187、156、159 人（依次为全局及上述五领域）。转录组来自 ROS 和 Rush Memory and Aging Project（MAP）的合并 ROSMAP 数据，n=411，APOEε4 携带者 108、非携带者 303，AD 病理存在 258、不存在 153；未报告两队列各自人数。76 人同时有两种组学；不能把 191 和 411 相加当作独立人数，也没有独立外部验证队列。

物种：人（human，Homo sapiens）；研究使用人类供者尸检脑组织，没有本文新做的其他物种实验。文献讨论中的动物研究不列为本文物种。

利益冲突：Zoe Arvanitakis 获 NIH、Illinois Department of Public Health 及开展临床试验的产业研究资助，担任国内外资助评审顾问、非营利与营利公司顾问（包括 Eisai、Novo Nordisk、Summus Inc.）、医疗法律案件专家顾问及 Frontiers in Dementia 编委；Hussein N. Yassine 与 Stan Louie 是 Pebrx Corp 创始人；其他作者声明无冲突。

| 论文声称什么 | 正文及补充材料实际有什么 | 公开代码实际算什么 | 同名或相关方法区别 |
| --- | --- | --- | --- |
| 六项 cPLA2 相关脂质比值 | Methods 定义 EPA/AA、DHA/AA、DPA/AA、TXB2/AA、LTB4/AA、LXA4/AA；先按组织重量与各自内标归一化 | 未给本研究代码链接；本地实现仅作六次相除 | 血清 EPA/AA、红细胞 omega-3 index、饮食 omega-3/omega-6 不是同一测量 |
| EPA/AA 与全局认知及终末下降关联 | 表 S4 给 Estimate、LB 95%CI、UB 95%CI，分 slope1、change point、slope2、intercept；不是完整预测系数表 | 不用关联系数生成个体认知值 | 人群关联不等于补充 EPA 的因果效果 |
| APOEε4/AD 病理可能改变部分关联 | 表 S5、S8、S9 和图 S1、S2 提供交互项及轨迹图 | 不生成个体分组预测 | 不用 APOEε4 给比值定义加权 |
| AA meta 和 AA compass 是互补通路指标 | S3 说明 GSVA/ssGSEA、MSigDB 及 COMPASS，但没有固定完整基因集、反应集及运行设置；S11 为关联结果 | 未公开本文成品实现，不在技能中近似重建 | COMPASS 上游通用算法不等于本文已经固定的 AA 评分 |

## 获取与逐项审计

核查日：2026-11-30。用户明确此机器无图书馆缓存；没有复制任何图书馆缓存文件入仓库。

- [ScienceDirect 期刊页](https://www.sciencedirect.com/science/article/pii/S2352396426003051) 已尝试打开，网页抓取返回 403；[The Lancet 全文页](https://www.thelancet.com/journals/ebiom/article/PIIS2352-3964(26)00305-1/fulltext) 也返回 403。
- [PMC 全文页](https://pmc.ncbi.nlm.nih.gov/articles/PMC13487890/) 返回浏览器验证；CDP 前置检查连接超时，未使用登录态。
- [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13487890/fullTextXML) 成功取得并读完正文、表及图注。XML SHA-256：`5054bb2e4f78b36383ac979960576f9f70afd07dd6f6cf27b27af853cba69902`。
- [出版社补充文件 mmc1.docx](https://ars.els-cdn.com/content/image/1-s2.0-S2352396426003051-mmc1.docx) 成功下载；[Europe PMC 附件包](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13487890/supplementaryFiles) 也成功取得，含正文三幅图的 webp/gif 及相同 mmc1.docx。两个渠道的 DOCX SHA-256 相同：`e73aaf0e61f83e4767ef154209f4c60063eb3685774dc0f5f731884cd4038ac1`。
- 全文只列这一个独立补充文件，Associated Data 重复链接不算第二份。DOCX 的所有表格与文本已读取；S1/S2 图包含在两个 EMF 中，提取内嵌 PDF 并渲染查看；S3 图为 PNG，已查看；正文图 1–3 均已查看。
- [RADC Research Resource Sharing Hub](https://www.radc.rush.edu/) 和 [Synapse](https://www.synapse.org/) 已打开。数据共享声明要求申请、委员会审批和数据使用协议；正文只给门户链接，未给本研究数据 accession 或公开代码链接。没有发布于 GitHub、Zenodo 或 OSF 的本研究资源链接可供克隆。S3 引用通用算法论文，不是发布本文的固定评分实现。

| 位置 | 已打开的内容及列名 | 对本技能可用的内容 / 缺口 |
| --- | --- | --- |
| 正文 Table 1 | Characteristics；All；APOEε4 carrier；APOEε4 non-carrier，mean (SD) 或 n (%) | 六项比值的组汇总；没有逐人的七项输入信号 |
| Methods S1 | 脑组织提取、LC-MS/MS、内标、QC、检测下限、归一化说明 | 读取预处理后的信号可直接相除；不是从原始色谱重算的完整内标映射 |
| Methods S2 | RNA-seq 测序及预处理 | 不用于脂质比值 |
| Methods S3 | AA meta 的 ssGSEA、AA compass 的 COMPASS 方法 | 不含本文固定的完整评分资源，不实现 |
| Methods S4 | 分段线性 CPM、协变量、随机效应及 Bayesian MCMC | 描述模型结构，没有完整固定预测器 |
| Table S1 | Description；可用 individuals/observations；PMI、少于3次、末次访视超2年排除列；最终 samples/obs | 样本流，不是个体比值算例 |
| Table S2 | Pair；Correlation；p；FDR | 六项比值的相关性 |
| Table S3 | 六项脂质比值行 × 全局认知和五领域列 | 相关性而非配对脂质输入 |
| Table S4 | Lipid ratio；Parameter；每个认知结局 Estimate、LB 95%CI、UB 95%CI | 主模型单项关联，未给全套基线/协变量参数 |
| Table S5 | Term；Parameter；各结局 Estimate、LB 95%CI、UB 95%CI | APOEε4 交互项，非个体预测表 |
| Table S6 | Description；主分析 samples/obs；至少4次访视且末次≤2年 samples/obs | 敏感性分析样本流 |
| Table S7 | Lipid ratio；Parameter；各结局 Estimate、LB 95%CI、UB 95%CI | 限制样本后的模型1 |
| Table S8 | Lipid ratio；Parameter；各结局 Estimate、LB 95%CI、UB 95%CI | 限制样本后的 APOEε4 交互模型2 |
| Table S9 | Lipid ratio；Parameter；各结局 Estimate、LB 95%CI、UB 95%CI | 限制样本后的 AD 病理交互模型3 |
| Table S10 | Characteristics；All；APOEε4 carrier；APOEε4 non-carrier | 转录组样本特征 |
| Table S11 | AA meta / AA compass × 六个结局；Slope 1、Change point、Slope 2、Intercept 的 Estimate[95%CI] | 评分与结局的关联，不是评分权重 |
| 正文 Figures 1–3 | 研究流程、相关热图、认知轨迹 | 没有配对信号输入的比值算例 |
| Figures S1–S2 | APOEε4 与 AD 病理分层的均值及均值±SD轨迹 | 无带精确个体输出注释的比值算例 |
| Figure S3 | 转录组样本流程 | 不是比值复现数据 |

## 原文内部差异

- 摘要/正文 EPA/AA 对全局认知 intercept 的 95% CI 上限为 0.455；表 S4 印为 0·445。技能不使用这项关联系数。
- 正文敏感性分析出现 TXB2/12-HHT；主面板和相应补充表是 TXB2/AA，不擅自添加第七种比值。
- 表 S5 后半部分的标签重复了 APOEε4 × TXB2/AA，末组写 LTB4/AA，而图 S1 说明相应 LXA4/AA 交互。保留来源差异，不用其建立个体预测。
- 图 S3 印出 632 → 609 → 514 → 411，旁边末步排除数为 113；514−113 不等于 411。不据此构造“复现成功”测试，分析样本数采用正文和表 S10 的 411。
- 图 1 中 LTB2 标签与 Methods 中 LTB4 不一致；实现按正文明确列出的 LTB4/AA。

本技能不冻结完整全文或附件，只保留出处、审计与方法合同；所有下载与提取文件留在仓库外的临时目录。
