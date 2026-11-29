# 来源和可行性检查记录

核对日期：2026-11-30。此机器没有用户指定的图书馆缓存目录。未向仓库复制全文 PDF 或附件。

已打开：

- [JAMA 期刊当前全文](https://jamanetwork.com/journals/jama/fullarticle/2481005)：正文 Methods、Results、Discussion、Tables 1–2、Figures 1–4、作者披露、补充材料列表。页面注明原文于 2016-01-25 更正。
- [PMC 作者接收稿](https://pmc.ncbi.nlm.nih.gov/articles/PMC4752167/)：用于交叉定位材料；以期刊当前版为主要依据。
- [唯一 Supplement PDF](https://cdn.jamanetwork.com/ama/content_public/journal/jama/934847/joi150162supp1_prod.pdf)：44 页，已通过期刊链接下载到临时目录并提取文本，公式页还逐项目视核对。裸 CDN URL 返回 403，期刊页面提供的带签名 URL 成功，运行本技能不依赖该临时签名。
- [更正记录 PubMed](https://pubmed.ncbi.nlm.nih.gov/26903348/)：Incorrect Version Published，doi:10.1001/jama.2016.0342。单独的 [JAMA 更正页](https://jamanetwork.com/journals/jama/fullarticle/2492854) 访问超时，未将其当成已读取全文；更正日期已由原文当前页面核实。

未发现独立的 xlsx、第二个 Supplement、GitHub、Zenodo 或 OSF 数据/代码发布链接。eAppendix 1 描述 STATA 程序协调分析，不等同公开了程序；正文链接 QxMD 是现成计算器，未用于取得常数或期望值。

附件 PDF 的 SHA-256：`502694627149c4236a6d1c835e0690f0d143ea3c1338bdd8ab9e759e43e94cd5`。

## 唯一附件逐项内容

| 部分 | PDF 页 | 读取内容及列名/图轴 |
| --- | --- | --- |
| 目录 | 1–2 | eAppendices 1–4、eTables 1–10、eFigures 1–11、eReferences |
| eAppendix 1 | 2–8 | 数据整理、队列说明；Cohort、Study Design、Baseline Years、Country/Region、Missing Variables、Creatinine、Albuminuria、ESRD；缺失表 Total N/Age/Sex/eGFR/ACR/DM/HTN/Alb/Phos/Bicarb/Calc；各模型样本表 Total N/4-variable/6-variable/8-variable |
| eAppendix 2 | 9–11 | 4/6/8-variable × 2/5-year；Original、Regional Calibrated Original–North America、–non-North America、Pooled；每行 S0、回归系数、中心值。第 11 页 Cox/Competing 的分风险组 Mean Predicted Risk，未附个体输入 |
| eAppendix 3 | 12 | 全部队列缩写和原研究引用 |
| eAppendix 4 | 13–15 | Study、List of sponsors；队列经费与致谢 |
| eTable 1 | 16 | Cohort、Diabetes、Hypertension、Serum Calcium、Serum Phosphorous、Serum Bicarbonate、Serum Albumin；N(%) 或 Mean(SD) |
| eTables 2–4 | 17–19 | 四/六/八变量 2 年；Study、Pooled、Original、Difference，C statistic 和 95% CI |
| eTables 5–7 | 20–22 | 同结构，5 年 |
| eTables 8–9 | 23–24 | 原始及 pooled 嵌套模型：2/5 year、4/6/8-variable、两种 Difference；总体及糖尿病、种族、年龄亚组 |
| eTable 10 | 25 | 地区、4/8-variable、2/5-year、Original/R cal，Brier Scores |
| eFigure 1 | 26 | 八变量原始方程 2/5 年 C 统计量森林图 |
| eFigure 2 | 27 | 六变量 original/pooled HR 表及 2/5 年 C 统计量森林图 |
| eFigures 3–6 | 28–35 | 北美四/八变量、2/5 年：Observed Risk vs Predicted Risk 的分组校准图 |
| eFigures 7–10 | 36–41 | 非北美对应校准图；点为分组均值，无个人输入 |
| eFigure 11 | 42 | 八变量地区基线图；群体中心特征，无个人示例 |
| eReferences | 43–44 | 37 项引用，无发布代码/个体数据文件链接 |

## 常数清单

所选方法只需要第 9 页两组加粗四变量行：年龄 -0.2201、male +0.2467、eGFR -0.5567、lnACR +0.4510；中心值 7.036、0.5642、7.222、5.137；年龄除 10、eGFR 除 5；S0 为 0.9750/0.9240（原始）及 0.9832/0.9365（非北美）。这些均已读取，无缺失。单位定义由正文、Table 2 和 Figure 4 图注核对。

没有用图线读数估计额外精度、从另一论文借常数或拟合在线计算器。
