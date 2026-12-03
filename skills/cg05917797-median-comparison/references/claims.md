# 来源核对

论文：Maihofer 等，Blood DNA Methylation Predicts Long-Term Risk of Dementia in Prospective Cohorts，medRxiv 2026，DOI 10.64898/2026.07.08.26357554。版本 v1，2026-07-13 发布；预印本，未经同行评审。核查日期：2026-12-03。

研究设计：基线血液甲基化与后续痴呆的前瞻队列关联，另有四个独立队列的复制和五队列荟萃分析。WHIMS 来源于激素治疗随机试验，但本技能使用的结论是未随机分配甲基化水平的纵向观察关联，不是激素治疗的随机比较效果。PubMed PMID 42523536 标有 Preprint / Journal Article。

物种：人（human）。血液队列、死后脑组织关联和血脑对应关系均为人体资料；引用其他物种背景不算本研究实验。

样本组（以正文 Methods、Table 1、Figure 2 及补充方法交叉核对）：

| 分析 | 总人数 | 发生痴呆 | 其他/未发生痴呆 |
|---|---:|---:|---:|
| WHIMS 主分析 | 5,999 | 777 | 5,222 |
| Generation Scotland | 9,045 | 251 | 8,794 |
| LBC1936 | 748 | 102 | 646 |
| ADNI | 216 | 18 | 198（按总数减病例数） |
| FHS Exam 9 | 907 | 42 | 865（按总数减病例数） |
| 四个复制队列合计 | 10,916 | 413 | 10,503（按总数减病例数） |
| 五队列合计 | 16,915 | 1,190 | 15,725（按总数减病例数） |

WHIMS 入组时 65–79 岁、基线认知健康女性，主要欧洲祖源；最初 7,479 人，6,416 份样本测甲基化，质控后 5,999 人。cg05917797 缺测 3 人，图 2 与补图 2 实际为 5,996 人，不能误写为 5,999。认知随访子组 1,910 人，蛋白组子组 2,390 人，p-tau217 子组 2,371 人，APOE 插补子组 5,112 人；欧洲祖源 p-tau217 分析 1,648 人。它们是重叠子组，不另行相加。外部脑组织 EWAS 及 Blood Brain DNA Methylation Comparison Tool / BECon 属于关联支持资料，不是本技能阈值推导样本；没有用其样本量或相关系数作个人输出。

利益冲突：medRxiv 文章页 Competing Interest Statement 已核对。加州大学董事会拥有相关表观遗传生物标志物专利及申请，Steve Horvath 是发明人；他是授权这些专利的非营利 Epigenetic Clock Development Foundation 创始人及有偿顾问。

其他样本：WHIMS 基因型 GWAS 子组 3,860 人；引用的 Generation Scotland 认知 EWAS 9,162 人；引用的死后脑组织荟萃分析 1,453 人。补图 3 各脑区配对数分别为 PFC 74、EC 71、STG 75、CER 71，不能相加当独立受试者。

原文内部差异：Table 2 五队列列头印出 1,120 病例，但摘要、Results 及逐队列病例合计为 1,190。本记录使用一致的逐队列合计，不把列头数字当作本技能验证值。主分析 5,999 与图 2 的 5,996 人差别由补图 2 的 3 人缺测说明解释。

## 可获取材料及实际读取内容

| 论文声称什么 | 补充表/材料里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| 图 2 按 cg05917797 M 值中位数分组 | 全文图注明确印出中位数；已查看曲线原图。没有个人输入与预测输出的算例，没有等号规则 | 文章及 Data/Code 页未给出本研究代码仓库链接；不声称已运行作者代码 | 不将其他甲基化时钟或痴呆甲基化评分当成本方法 |
| 补充方法解释外部队列 | 已取得 media-1.docx，读取 GS、LBC1936、FHS、ADNI 的处理、入排标准、结局和 Cox 模型结构 | 其中点名的 R 软件包是分析依赖，不是已发布的个人风险计算器 | Zhang 等的 ADNI/FHS 研究是外部输入来源，不替代本文的 WHIMS 中位数 |
| 补图 1–5 支持 EWAS、分布与血脑比较 | 五张图均已查看；补图 2 说明 3 人缺测。其余为 QQ、血脑相关、BECon 和 Manhattan 图；不提供个体预测表 | 无训练模型成品或可执行的分组代码可核对 | Blood Brain DNA Methylation Comparison Tool 与 BECon 仅作组织比较资源 |
| 补表 1–6 和补充数据 1–3 被正文引用 | 未取得；不能列列名，也不能判断是否含完整模型参数。已下载 DOCX 的 XML 中没有表格、嵌入表格/数据对象或外部链接；只有方法和五张图 | 未发现本文 GitHub、Zenodo 或 OSF 发布链接。Data/Code 页注明数据向作者合理申请；PMC 声明需 WHI 审批及数据协议 | 不能用他人代码、第三方预测值或主文单个 logHR 拼装个人风险模型 |

正文 Table 1 为 WHIMS 人口特征，Table 2 为合并 EWAS 结果，均已读取。补充方法给出了模型结构，但没有完整个人预测方程。当前数值对照只需图 2 一个常数，未取得的表格不参与计算。关于阈值与个人算例的局限见 contract.md。

## 检索记录与文件边界

- 本机没有用户指定的图书馆缓存根目录；没有从缓存复制任何文件到仓库。
- [medRxiv 全文](https://www.medrxiv.org/content/10.64898/2026.07.08.26357554v1.full)：直接访问遇到 Cloudflare，经文本读取取得全文；PDF 直链未成功。已读 Methods、Results、表 1–2、图注和数据声明。
- [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13405541/)：取得完整 HTML，并经 [Europe PMC fullTextXML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13405541/fullTextXML) 交叉核对。图 2 原图已查看。
- [medRxiv 补充材料页](https://www.medrxiv.org/content/10.64898/2026.07.08.26357554v1.supplementary-material)：列出一个 supplementary methods and figures 文件（357554_file02.docx，下载名 media-1.docx），未列出独立补表或补充数据下载。
- [发布的 DOCX](https://www.medrxiv.org/content/medrxiv/early/2026/07/13/2026.07.08.26357554/DC1/embed/media-1.docx?download=true)：直接下载被拦，但文本读取成功；随后从 [Europe PMC supplementaryFiles](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13405541/supplementaryFiles) 完整取得原始文件，解包检查正文、关系、图像和嵌入对象。附件包只有主图图片及 media-1.docx，无独立表格或数据文件。PMC 的 media-1.docx 直链返回下载验证页；CDP 连接检查超时，未操作用户浏览器标签页。
- [Data/Code 页](https://www.medrxiv.org/content/10.64898/2026.07.08.26357554v1.external-links)：已读，注明数据可向作者合理申请，没有公共仓库链接。本任务没有联系作者或申请受控数据。
- [文章页](https://www.medrxiv.org/content/10.64898/2026.07.08.26357554v1)：用于作者、发布日期及利益冲突核对。

原始 media-1.docx SHA-256：`56511311a7c5090ab1dc2d8558b90a93f9072011ffb47ee02f9a56568607cc00`。下载文件全部留在临时目录，未把全文、DOCX 或图像复制进技能。该技能无运行时外部数据依赖。
