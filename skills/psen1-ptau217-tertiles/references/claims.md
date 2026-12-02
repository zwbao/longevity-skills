# 证据与材料核对

研究：Bittner 等，EBioMedicine 130，2026，106390；同行评审原创研究。
设计为 API ADAD Colombia 随机试验的二次、探索性分析（rct_secondary），
第二代 pTau217 检测为事后分析；不把主试验预设治疗结局当作此分层的效力证据。

全部样本：252 名哥伦比亚家系成员，85 名 crenezumab 组突变携带者、84 名
安慰剂组携带者、83 名安慰剂组非携带者。第二代 pTau217 基线可用人数
分别为 79、77、79（Table 2）。Fig. 4d 合并两治疗臂的 156 名携带者，
三个三分位组各 52 人；79 名非携带者为图中对照。PET 分组有 168 名携带者，
不能与血浆分组人数互换。另有 127 人提供可选 CSF 样本。
无独立的三分位验证队列；补充方法的 WRAP 616 人（认知未受损 543、
受损 73）用于另一个双阈值策略，不能宣称为本三分位分类的外部验证。

物种：人（human / Homo sapiens）。引用的既往动物或体外研究不计入本文实验物种。

利益冲突：已读 Declaration of interests。TB、CS、DC、DH、MD、VP 为
Roche／Genentech 员工并持 Roche 股票；GK 为 Roche Diagnostics 员工；
JN、KMS、RSD 在研究时受雇于相关公司，KMS 持股、RSD 可能持股或期权。
NJA 披露多家检测／制药企业顾问及讲课关系、包括 Roche 的顾问委员会，
并披露远程血液采集和神经标志物分析专利申请。EMR 为 ALZPath 联合创始人和顾问，
披露以生物标志物结局加速 AD 预防研究的专利及企业顾问关系。
DJS 有 Prothena 顾问、未行权期权、Roche 数据安全委员会及 Eisai 顾问关系；
RCA、YTQ、JBL、PNT 等披露企业顾问或合作关系及研究资助；FL 披露 NIH/NIA、
Roche、MSD、Biogen、Tau Consortium 资助；HP、DJS、RCA、YTQ、YS、JBL、PNT、EMR
另有学术／政府／基金会资助。SRR 现受雇 IQVIA，声明其未参与本研究。
其余作者声明无冲突。研究由 NIA、Banner、Genentech 和 Roche 资助，
Roche 资助文稿编辑；Avid/Lilly 部分支持 florbetapir PET。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 相关但不同的方法 |
|---|---|---|---|
| Results 与 Fig. 4d 用 0.258、0.476 pg/mL 分三组 | mmc1 未提供个体浓度—分组算例；没有额外三分位权重 | 本文未点名发布本分析代码仓库；本技能只实现印出的比较规则 | Fig. 4b 的阴性／中间／阳性双阈值策略 |
| 高三分位组 52 人，五年进展估计 53.8% | Table S1 是按 PET 状态分组的安慰剂组临床进展及样本量，不是 pTau217 三分位概率表 | 无个体数据，不重建 KM | Table S1 安慰剂组五年进展 0.374、0.119，不能替换正文合并组数值 |
| 第二代检测在 Methods 中明确 | 血液处理为 EDTA 血浆；双阈值推导方法提到 Roche cobas e801 RUO | SPM、FreeSurfer 等为影像处理工具，不是本分层计算器 | 第一代 pTau217、其他平台、对数浓度均不同 |
| 试验纵向轨迹用于预防研究设计 | Table S2 给出认知结局均值变化、样本量及估计试验所需人数 | 补充方法提及 R 4.4.3 power.prop.test，但未提供本分析代码仓库 | 研究级试验样本量不是个人结果 |
| plasma pTau217 对 PET 阳性的 AUC 约 0.78 | Fig. S1 印出 AUC 0.778，95% CI 0.702–0.854；图注用 >24.1 CL | 没有用 AUC 推导个人概率 | 正文 PET 分类用 ≥24.3 CL，未自行消除差异 |

## 已打开的材料及位置

核对日期：2026-12-03。无本机图书馆缓存目录。原始全文与附件仅下载到临时目录，未复制进仓库。

- 出版社 [ScienceDirect 文章页](https://www.sciencedirect.com/science/article/pii/S2352396426002744) 与 DOI：直接网页访问失败；改读 [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13400256/)，并取得 [Europe PMC fullTextXML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13400256/fullTextXML)。正文仅列出一个附录文件。
- [Supplementary Appendix / mmc1.docx](https://ars.els-cdn.com/content/image/1-s2.0-S2352396426002744-mmc1.docx)：出版社附件成功下载并解压读取全部正文、表格、内嵌图像；PMC 附件直接下载未成功，Europe PMC 附件整包下载超时，不用失败副本作为证据。没有未打开的该文补充文件。
- 补充 Methods：纳入规则、样本处理、双阈值策略及样本量计算；Supplementary Table 1 列为 Amyloid status at baseline、Year、Cumulative progression in placebo arm (95% CI)、Estimated n per arm to detect 50% reduction in progression (95% CI)。
- Supplementary Table 2 列为 Endpoint、Amyloid status at baseline、Week、n (placebo arm)、Mean change from baseline (95% CI)、Estimated n per arm (95% CI)。两个表没有个人血浆三分位示例；Fig. S1 是 ROC 图。Equitable Partnership Declaration 已读。
- [Fig. 4 原始图](https://ars.els-cdn.com/content/image/1-s2.0-S2352396426002744-gr4_lrg.jpg)：已查看四个 panel 和 at-risk 人数表，不从曲线像素估算概率。
- [NCT01998841](https://clinicaltrials.gov/study/NCT01998841) 及注册 API：列出 [Study Protocol v11, 2022-05-10](https://cdn.clinicaltrials.gov/large-docs/41/NCT01998841/Prot_000.pdf) 和 [SAP v2, 2022-03-09](https://cdn.clinicaltrials.gov/large-docs/41/NCT01998841/SAP_001.pdf)。两份 PDF 均已下载、提取文本，核对生物标志物相关部分；无 0.258、0.476 或 pTau217 三分位算例。
- Data sharing statement 的 [USC LONI](https://loni.usc.edu/research/projects)、[NCRAD 样本申请页](https://www.ncrad.org/accessing_data.html) 及 [API-ADAD 页](https://www.ncrad.org/access-samples/available-samples/api-adad/) 已打开：研究数据／样本通过申请共享，没有在本次核对中取得个体记录。未发送数据申请。
- 补注 [NeuroToolKit 数据入口](https://www.alzheimersdata.org/ntk) 已打开，返回 AD Data Initiative 导航页；不是本文个体分层示例。
- 正文点名的 [SPM 网站](https://www.fil.ion.ucl.ac.uk/spm/) 已打开，属于影像软件，本技能不处理影像。全文及附录未给出本文分析专用 GitHub、Zenodo、OSF 或其他发布的代码包，故无此类仓库可克隆。

单位与分组差异的处理见 contract.md。本技能不填补双阈值单位缺口，也不把队列背景包装为个人风险模型。
