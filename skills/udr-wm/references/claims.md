# 论文与材料核查

研究设计：基于英国生物银行（UK Biobank）人群影像的方法研究、横断面表型关联和多阶段GWAS，非干预试验。
物种：人（human，Homo sapiens）。本文没有动物干预实验。
利益冲突：H.C.收到Character Biosciences咨询费；其他作者声明无利益冲突。
文献：Zhao等，Nature Communications 17, 7150 (2026)，DOI 10.1038/s41467-026-73996-z。

## 样本组与原文差异

开发集6130人、混合族裔，75%训练、25%验证；独立分析集25,875人，发现集17,376、复制集8,499。
Fig.1合计32,005。Methods另称30,789名英国祖源个体用于影像，以及质量控制后30,789名欧洲祖源个体、
8,931,083个变异；这与主图25,875的分析集口径不完全一致，未替作者合并或更正。
Methods说明年龄40–80岁、女性52.7%。
疾病病例：AD 63、PD 102、EPI 416、MS 216、SCZ 36、DEP 2550；对照按疾病在训练折内下采样，
正文示例写26,000名对照而非逐病完整人数表，故不凭推算补齐。Fig.2d源数据有10折而Methods写5折；
只记录这一差异，不复算疾病概率。Reporting Summary写“No replication”，但主文/补充图11明确描述
发现与复制设计。Source Data Fig.2a_1有26,285条记录，Fig.2c有17,402条预测记录，也不能视为完整配对验证集。

## 对照表

| 论文声称 | 补充材料实际内容 | 代码／数据实际提供 | 同名或相关方法区别 |
|---|---|---|---|
| FA全脑影像编码为128维UDIP-FA | Supplementary Fig.1架构图 | Model/model.py、dataset.py、inference.py；Drive的AE_FAMAP.ckpt可下载并严格匹配架构 | UDR-WM是方法，UDIP-FA是其表型；不是UDIP-T1或UDIP-T2 |
| 表型对年龄敏感 | Fig.2c及Supplementary Fig.7、18有群体预测性能 | Fig.2c.csv为实足/预测年龄，无可部署SVR权重 | 本技能不输出脑龄或年龄差 |
| 脑区FA能被表型解释 | Supplementary Data 1：Traditional FA metric、R2 Score、P values | 48脑区回归解释率；没有128系数及截距的个人预测方程 | 不把ROI平均FA当作全脑体素输入 |
| SNP遗传率和关联 | Data 2：UDIP-FA、Heritability、P-value、FDR；Data 3：rg、SE、Z、P等；Data 4–7：lead SNP及locus、p等 | 遗传分析脚本及汇总统计 | 遗传率不是某个人的遗传风险 |
| 基因及功能富集 | Data 8：MAGMA基因统计；9：FUMA注释；10：ToppGene富集；11：MAGMA基因集；12：外部GWAS来源 | 下游R及notebook代码 | BETA列是基因集关联，不是编码器系数 |
| 疾病网络与药物关联 | Data 13：8种疾病基因集；14：Protein1、Protein2、Combined_score；15：基因药物关系 | 网络文件及Cytoscape会话 | 无个人用药排序或药物剂量合同 |
| 可解释的空间图 | Source Data Fig.2e/f/g.nii；可视化网站的WM_stat CSV | 统计图及富集表，不是原始个人FA | 不能把区域统计值当成FA或正常界值 |

## 已打开的全部补充附件

期刊链接均写入 `skill.json.paper.supplements`。文件名前缀为 `41467_2026_73996_`：

- `MOESM1_ESM.pdf`：Supplementary Information，图1–20，已读正文/图注并查看图1的BN架构图。
- `MOESM2_ESM.pdf`：Description of Additional Supplementary Files，列出15张数据表的用途。
- `MOESM3_ESM.xlsx`：Supplementary Data 1–15，逐表解析，列名如上；无个人编码器系数表。
- `MOESM4_ESM.pdf`：Reporting Summary，软件、样本及预处理说明，已读。
- `MOESM5_ESM.pdf`：Transparent Peer Review file，含对代码缺失、泛化与小样本分类的意见和作者回复，已检索并阅读有关代码/模型回复。
- `MOESM6_ESM.zip`：Source Data，读取全部89个科学文件、检验ZIP CRC；其余为目录或macOS元数据。
  包含主图2–6的CSV、三个NIfTI图、TRN/PPI/共表达网络、DGIdb表及Cytoscape会话，未包含原始个人FA。

正文完整HTML可通过期刊公开地址获取（浏览工具首次报错，直接HTTPS获取成功）；没有本机订阅缓存。
GitHub固定commit已克隆，Drive权重完整下载并逐张量检查；Zenodo网页/API/导出返回403，不能声称已打开该存档。
可视化页及Dim_0.csv已打开；其余基因数据库和外部GWAS是下游关联来源，不参与个人FA编码。
