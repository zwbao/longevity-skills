# 证据核查

出处：Choi 等，medRxiv，2026，v2（2026-07-08），DOI 10.64898/2026.04.22.26351478。预印本，未经同行评审。

研究设计：人群观察研究，主要结论来自模态年龄差、GWAS、遗传相关和现患疾病关联的横断面分析；不是随机试验，不据此推断降低年龄差会降低疾病风险。PubMed PMID 42465926 标注 Journal Article / Preprint。

全部样本组：UK Biobank 多模态分析共101,621人；ECG 77,133、CMR 72,879、颈动脉超声72,270、眼底88,084，组间有重叠，不能相加。四模态完整分析15,343人。每个模型约5,000人作训练（正文未列精确训练/验证/测试拆分人数）。GWAS限无亲缘关系的欧洲遗传祖源参与者并排除遗传性别不一致及性染色体非整倍体，质控后各模态精确人数未印出。PRS目标组UK Biobank 336,825人、外部All of Us Controlled Tier v8 168,878人；两组限匹配的欧洲祖源，UK Biobank目标参与者未用于原AI年龄模型训练。单细胞分析采用人心肌参考图谱166,636个细胞、14类主要细胞；重处理的健康参考供体人数此文未明确，不能将细胞数当人数。未另行报告病例/健康对照拆分的独立招募队列。Table 1列各模态现患疾病人数及比例。

物种：人（human / Homo sapiens）；四模态队列、All of Us及重分析心肌单细胞均来自人，无本研究动物干预实验。

利益冲突与资助（正文Disclosures/Acknowledgements）：R.B.C.获Sarnoff Cardiovascular Research Foundation支持。R.K.获NIH NHLBI/NIA支持，是JAMA副编辑，经Yale接受Blavatnik Foundation、Bristol-Myers Squibb、Novo Nordisk、BridgeBio研究资助，是Ensight-AI和Evidence2Health共同创办人，并列多项待审专利（WO2023230345A1、US20220336048A1、63/346,610、63/484,426、63/508,315、63/580,137、63/606,203、63/619,241、63/562,335）。E.K.O.获AHA、Robert A. Winn、Wiesman、Yale Pepper及NIH CTSA支持，列Yale申请中及Oxford授权Caristo的专利，声明在本研究范围之外；是Evidence2Health共同创办人，曾咨询Caristo及Ensight-AI，收取Clinical Education Alliance酬金，任European Heart Journal副编辑。P.M.C.是ACE Health与Ensight-AI创办人及股东。原文没有写这些关系证明结果有偏，也不能改写成无利益冲突。

| 论文声称什么 | 补充材料实际可核对什么 | 代码实际算什么 | 同名或相关的其他项目 |
|---|---|---|---|
| 四个模型分别输出年龄，BAG为预测年龄减实足年龄 | Supplementary Methods被正文引用但无附件链接；训练细节未核对 | Code Availability称发表后公开；未提供可克隆仓库和权重，无法验证上游预测 | Attia ECG-age、其他心血管或眼底时钟并非此模型；不互换输出 |
| BAG严格超过各自MAE即用于描述性加速分组，完整四模态计数0–4 | 无需额外系数；正文Methods与Results已完整给出 | 本技能仅实现这段后处理，不声称复现训练管线 | 无总体加权“心血管年龄”；不移植PhenoAge或其他时钟 |
| 38个独立显著位点，模态间部分独立 | Supplementary Materials的GWAS注释未挂出，不能自行补全名单 | GWAS汇总统计声明发表后存入GWAS Catalog或其他仓库，无当前数据链接 | REGENIE、FUMA、LDSC是引用的通用软件，不是本研究模型权重仓库 |
| PRS与现患疾病关联在All of Us部分方向一致 | 补充方法、补充图未能打开 | 没有公开完整效应等位基因与权重表，不能算个人PRS | PRSice-2引用软件不能代替本文分模态权重 |
| 单细胞结果提出可能的细胞背景 | 未拿到额外补充数据 | 未公开本文完整处理管线 | Koenig等2022的人心肌图谱是被重分析资源，不是个人年龄输入 |

v2摘要与正文均报38个位点，无需用早期版本替换。检索到的v1题名不含Multimodal，Figure 2图注描述过预测年龄超过实足年龄；本技能固定用v2正文与图注一致的BAG严格大于MAE规则，不混用v1的零阈值表述。v2 Table 1列名为ECG、CMR、Carotid、Fundus；行含N、Chronological Age、Biological Age、Sex (Female)、Race、BMI、Hypertension、T2D、CAD、Hypercholesterolemia，只作队列描述，不拿均值冒充个人实例。
