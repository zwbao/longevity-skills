# 来源和提取审计

核查日期：2026-12-04。此任务未提供本机图书馆缓存位置。下载材料保留在临时目录，
仓库只保存计算必需的参数转录及说明，没有复制完整论文或患者数据。

- [出版社全文](https://www.nature.com/articles/s41746-026-02913-x)：HTML全文，含Methods、
  Data availability、Code availability、Competing interests及正文图表说明。
- [唯一补充文件：Supplementary Information](https://static-content.springer.com/esm/art%3A10.1038%2Fs41746-026-02913-x/MediaObjects/41746_2026_2913_MOESM1_ESM.pdf)：
  已下载和打开。文章页面未列其他单独xlsx、Appendix、eMethods、Zenodo或OSF文件。
- [作者代码](https://github.com/suxian06/patient-topic-modeling)，克隆并检查commit
  `b123169bf171fa854369df80ddf005da70029089`。仅两个notebook：
  `reproducing.ipynb`（124 cells）和 `Topics of all 70 clusters.ipynb`（48 cells）。
  包含作者本地路径引用；这些CSV与训练后模型未附带。
- [comorbidipy](https://github.com/vvcb/comorbidipy)：正文点名的CCI工具，已克隆并查看
  年龄校正分的定义；本技能不调用该工具或复现其绝对评分。
- [Europe PMC记录](https://europepmc.org/article/MED/42337381)：核对原创出版类型和卷期年2026。
- 数据声明中的[eMERGE Network](https://emerge-network.org/)是受限患者数据申请渠道；
  未申请或下载受限患者数据。文章没有列可直接公开获取的本研究患者级数据文件。

## 全部补充材料内容

| 内容 | 已核对的实际字段/用途 |
|---|---|
| 补图S1–S2 | 分群评估、表型网络频率；不是个人CCI例子 |
| 补图S3–S4 | 年龄预测及SHAP；不是CCI模型参数或差值例子 |
| 补图S5–S6 | 性别差异、嵌入主成分 |
| 补图S7–S9 | 高CCI群的表型、UW死亡验证、首次记录年龄回归前20项；未印完整个人差值输入输出 |
| 补图S10–S13 | 伪衰老速度、模拟、随访校正、聚类比较、特征分布 |
| 补表1 | Odds、p-values、FDR_BH、Bonferroni (p < 0.05)、Cluster |
| 补表2，PDF26–32页 | Phecode、Coefficient-sex、Coefficient-age、Coefficient-age:code、Coefficient-code、R²、pvalue-sex、pvalue-age、pvalue-age:code、pvalue-code |
| 补表3 | Cohort、N samples、Age (mean + std)、Sex (female)、Race |
| 补表4 | phecode、pval、coef、ci_low、ci_high、c-index（实际为Cox结果，标题误为人口统计表） |
| 补表5 | PC3–5：variable、df、sum_sq、mean_sq、F、PR(>F) |
| 补表6 | Phenotypes、Phecode、h2、Median onset age |

补充PDF SHA-256：`675d89da6ddfbbe746b18284a7503951fb6d824cbbfd52fb03cc43956cdfcea9`。

## 表2冻结方式

`data/table2.tsv`由PDF文字坐标逐格提取；同一格换行的数字顺次连接，例如
`0.00107`接`182`成为`0.00107182`，没有补位、拟合或猜测。
Phecode也有换行，`250.4`接`2`为`250.42`。共82行且编码唯一，集合与补表4逐项一致。
另用`pdftotext -layout`固定列重建核对76行所有10列；其余6行是分页首行，
通过坐标提取和页面文字核对。第28页已渲染视觉确认列对齐与401.1整行。
数字原始字符串保留在TSV；`pdf_page`为新增来源页码，未改变原表数值。

仅`coefficient_onset`与`coefficient_age_onset`进入差值计算。其余列为审计保存，
不是本技能的输入或个人输出。作者与出版社原文以CC BY 4.0公开；本转录保留上述归属、
来源URL与修改说明，数据文件SHA-256记录于skill.json。
