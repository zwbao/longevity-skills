# 论文与发布材料核查

核查日期：2026-12-04。引用年份为卷期年 2026；npj Digital Medicine **9:709**；Luo 等。

- **研究设计**：人群 MRI 方法开发、多中心验证与四例纵向影像概念验证。PubMed PMID 42265218 类型为 Journal Article，Europe PMC/PMC13586356 XML 为 research-article；不是综述或干预试验。清单主证据类型为 method。
- **全部样本组**：Results 研究数据段报告总计 1797 人，年龄 11–80；内部队列 1597，训练 1224、验证 198、内部测试 175；外部测试 200，明确不参与训练/验证。Methods 报内部队列女性 557、男性 1040。四中心为西京骨科医院、西安北方医院、山东潍坊骨科医院、金华中心医院。Table 3 将外部验证分为 Weifang_Spine 和 Zhejiang_Spine，未逐中心印出人数，不自行分配 200。分割模型另称使用 200 例、五折交叉验证，没有说明与上述组的重叠，不加总成新总数。图 6 四例为男 54、56 岁，女 44、73 岁，是否与主队列重叠未交代；它们不是新的独立前瞻验证队列。
- **物种**：人（human / Homo sapiens）；没有本文新做的动物或细胞实验。
- **利益冲突**：作者声明无竞争性利益。资助为文末所列国家、地方科学基金和高校项目，未据此推断商业利益。

## 已打开的材料

1. [期刊文章页与完整正文](https://www.nature.com/articles/s41746-026-02848-3)：公开获取成功；[正式 PDF](https://www.nature.com/articles/s41746-026-02848-3.pdf) 为 13 页，已打开并提取文字。
2. [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13586356/fullTextXML)：包含三张完整表和方法小节。期刊 HTML 所有链接与 XML 中的 supplementary-material/media 项均已检查，没有单独补充表、Appendix、eMethods 或附件下载链接；标题 Supplementary materials 是正文方法小节，含网络结构与式（10）–（14），不是未打开的外链。
3. **Table 1**（PDF 第 5 页）：列为 Index\\anatomy、L1–L3、L1–L5、L1–S1、L4–L5；行为 PCC、SRCC、RMSE、Mean_MAE、分年龄段 MAE、CS 与 MCS。是性能统计，不是个人模型权重。
4. **Table 2**（PDF 第 5 页）：列为 Methods、MAE、RMSE、Pearson’s r、SRCC、CS5、MCS5；各算法比较，没有个人输入输出。
5. **Table 3**（PDF 第 7 页）：两组列 Weifang_Spine、Zhejiang_Spine，各含 L1–L3、L1–L5、L4–L5，行仍是各评估指标；没有个体预测示例或每中心样本数。
6. [Fig. 6 原图](https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41746-026-02848-3/MediaObjects/41746_2026_2848_Fig6_HTML.png) 已视觉读取，图 6a 是本技能的数值验证依据。式（8）–（9）位于 PDF 第 10 页。
7. [论文指定 LumbarAging 仓库](https://github.com/LorraineAnlinLuo/LumbarAging)，已克隆并核查，固定提交 **8bbdbce13ea955758fedae330379e04ed8ab3133**。已读 README、predictAge.py、Delta.py、base_trainer.py 及相关结构/数据加载代码；完整树已列出。GitHub Releases 为空，无额外发布附件，README 未列 Zenodo、OSF 等外部数据源。
8. 仓库 **best_model.pt** 为约 14 MB 的模型归档，检查到 model 键、encoder 权重及 118 个张量存储；仅检查归档和 pickle 指令，不执行反序列化。两份 `.nii.gz` 样本均已打开头信息，尺寸 224×224×8。**all_label.xls** 已用 xlrd 打开所有 sheet：Sheet1 为 1496 行、4 列，无表头，内容类型为影像文件名/年龄/性别/数据分组；Sheet2、Sheet3 为空。它不是各节段预测值或系数表，不在技能中复制其个人行数据。
9. Data availability 声明完整研究影像需共享协议申请，不是公开队列；没有联系作者或尝试获取受限数据。现有公开小样本与模型未做完整推理运行，本技能不声称重现网络性能。

| 论文声称什么 | 补充表／发布材料实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| L1–L3 适合作估龄基线；Table 1 MAE 2.592 年 | 内嵌方法小节说明网络；Table 1–3 给性能统计 | slice ensemble 模型结构、训练/测试脚本、单个 best_model.pt；没有明确的全部节段权重映射 | 只使用论文指定的 LorraineAnlinLuo/LumbarAging；未采用其他同名项目 |
| Age Delta 为预测年龄减实际年龄（式8） | 图6a基线53.71、实足54、差-0.29可直接复算 | Delta.py 使用 true_values - predicted_values，方向与正文相反；本实现以正文为准 | 其他脑龄/血液年龄的 Age Delta 不是此输入 |
| Age Selta 为目标节段预测年龄减 L1–L3（式9） | 图6a四个预测年龄及三项Selta齐全 | 未发现独立的通用Selta计算接口；推理脚本用固定裁剪和本地路径 | 不用其他腰椎模型或其他器官时钟替代 |
| 方法段以绝对差3年判断，结果图5以正差大于3判断 | 图6b/c把部分负差打印为正幅度，图6d基线Delta符号也不同 | 不用代码反向差替换正文式8；不从图注拟合新公式 | 无 |
| 四例纵向结构进展支持可行性 | 只有少量病例，没有个人疼痛或神经症状概率方程 | 未提供临床症状风险模型 | 不将其他风险模型拼接进来 |

## 需要保留的差异

- 摘要的 MAE 2.59 与 Table 1 的 2.592 是精度差；只用于研究说明，不当成本人误差或阈值。三年界限没有给出可供本技能计算的个体置信区间。
- Results 总样本 1797 与 Methods 特征分析 1597 指不同组，后者不含 200 外部测试，不混用。
- 原文一处称 adults，但纳入下限是 11 岁，保留数值而不误写成全部成年人。
- 分割区域有 16 与 15 两种计数，本文不运行分割，未替作者合并或修正。
- 图 6d 图片标 73→79 岁、图内及 Results 为六年；图注文字却写五年。技能不据此生成随访时间。
- Fig. 6b/c/d 符号问题与阈值方向问题详见 contract.md；不将这种冲突隐藏为舍入误差。
- 论文讨论提出治疗阶梯和随访频率，但没有通过本研究验证这些个人决策，本报告不转化为治疗建议。
