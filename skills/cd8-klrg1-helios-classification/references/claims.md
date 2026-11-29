# 证据与材料核对

论文：Schenk 等，Aging Cell 25(12), e70852（2026），
[DOI](https://doi.org/10.1111/acel.70852)。Europe PMC 将其列为 research-article / journal article，
PMID 43078654，PMCID PMC13796034；不是综述或预印本。

## 研究设计、样本、物种与利益冲突

- 设计：以健康人血液免疫表型横断面比较和离体刺激功能实验为主；
  VITAL 疫苗样本用于探索性关联分析，不是随机试验预设主要结局的疗效估计。
- 补表 1：29 名健康荷兰血库供者，表内实际年龄 22–73 岁，男女均有；
  图 3 年龄/CMV 四组依次为 20–40 CMV−（9）、20–40 CMV+（6）、
  50–75 CMV−（6）、50–75 CMV+（8）。方法描述范围为 20–75 岁，Results 2.1 写 20–70 岁；
  不用后一处范围覆盖补表中 72、73 岁供者。
- 实验为重叠子集，不相加为独立总人数：图 1a / CD69 响应 16 名；图 1b、图 3 表型 29 名；
  图 2 TCR/细胞因子功能 8 名；抗体依赖激活 11 名；补图 6 分选 T 细胞直接激活实验 4 名。
  补图 7 的 16 人按年龄/CMV 分组为 5、3、4、4。
  补表 1 第一实验列标题含 S6 并合计 16，补图 6 图注明确 n=4；不能把该列的 16 全当 S6 样本。
- 补表 2：VITAL 子组 32 名，实际年龄 27–89 岁，包含 60 岁以下参与者；
  正文用“predominantly aged 60 and older”，不能将全组描述成均为 60+。
  此组不是分类器的独立准确率验证集。论文未给出外部验证误差或个人预测模型。
- 对照：同供者未刺激 medium 对照；抗体依赖实验有 uncoated、PBS/无血清条件；
  分选 T 细胞用于排除其他免疫细胞介导。无额外动物实验。
- 物种：人（human / Homo sapiens），研究对象为人体 PBMC 与分选 T 细胞。
  抗体试剂来源和灭活病毒刺激物不视为动物研究对象。
- 利益冲突：作者声明无利益冲突。经费包括荷兰卫生、福利与体育部及 VITAL 的
  IMI2 806776；后者含欧盟 Horizon 2020 与 EFPIA 企业支持。未见作者声明相关专利或受雇冲突。

## 主张对照

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
| --- | --- | --- | --- |
| 四标志物细分 A–I | 补图 1c 列细分组合，补图 3 含分支、表型、功能与频率；图 1/5 提供完整九类定义 | 未链接公开代码；本实现只做已门控计数的确定性聚合 | 不是免疫年龄时钟，也不等同传统 CD45RA/CD27 naïve/Tcm/Tem/Temra 四分法 |
| 随年龄及 CMV 有不同变化 | 补表 1 的供者信息和补图 7 的分组刺激响应；不是个人正常范围 | 无公开拟合模型或独立预测成品 | 不是 CMV 感染诊断方法；本技能不读取 CMV ELISpot |
| 与疫苗后 T 细胞响应有关 | 补表 2 只有 Participant、Age、CMV serostatus、Sex；未给个人 A–I 与结局数值表 | 研究数据需申请；没有个人风险系数或校准方程 | 不是疫苗有效性预测或接种决策工具 |

## 打开过的材料与列

1. [Wiley 全文](https://onlinelibrary.wiley.com/doi/10.1111/acel.70852)：Results 2.1–2.5、
   Discussion、Methods 4.1–4.7、Table 1、声明及补充材料列表。Table 1 列为
   Fluorchrome、Marker、Clone、Staining、Company；Helios 为 intracellular。
2. [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13796034/fullTextXML)：
   与期刊全文交叉核对；没有发现被点名的 GitHub、Zenodo、OSF 或数据下载仓库。
3. [Europe PMC 全部附件包](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13796034/supplementaryFiles)：
   已下载并打开全部两个补充文件以及主图图像。未把下载原件复制进技能仓库。
4. `acel70852-sup-0001-Figures.pptx`，PMC 文件名 `ACEL-25-e70852-s002.pptx`：
   Sup Figure 1–7 共七张幻灯片。S1c 列为 Subset、Phenotype、Average % of CD8+ T cells、Nr of cells；
   两个并排表分别为 1–40 和 41–81。S2 为响应门控/标志物稳定性，S3 为分群及表型功能，
   S4 为功能门控，S5 为抗体依赖实验门控，S6 为分选细胞验证，S7 为年龄/CMV 分组响应。
   未把嵌入图片与文字标注间的差异隐藏为已完全一致。
5. `acel70852-sup-0002-Tables.docx`，PMC 文件名 `ACEL-25-e70852-s001.docx`：
   Supplemental Table 1 列为 Donors、Age、CMV serostatus、Sex、
   Fig 1a/S3b/S6、Fig 1b/3/S1b/S3c、Fig 2 aCD3/IL-2/IL-15/Med、Fig 2 FcyR；
   Supplemental Table 2 列为 Participant、Age、CMV serostatus、Sex。
   两表均已读取，并非推定其没有参数。

## 差异和限制

补图 3a 的 CD45RA− 分支 CD28 正负标签与正文及图 1、图 5 相反；本实现以后一组一致来源为准，
详见 contract.md。未匹配类别保留为未分类，Discussion 明确承认 subset 50 未分配。
图 4 图注写接种后 28 天，Results 2.4 写 7 天；没有擅自统一这个时间点，也不实现疫苗预测。
小样本、主要健康荷兰人群、未按性别分析、以分子标志物代替直接杀伤实验，均限制泛化。
图 5 的群体功能分档不能当个人功能检测。完整个体计数及输出未公开，validation 保持 draft。
