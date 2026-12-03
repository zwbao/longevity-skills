# 材料核查记录

核查日期：2026-12-04。未提供图书馆缓存路径。出版社 HTML 与完整 PDF 均下载并阅读，附加材料 18/18 下载成功；没有未下载的已列出附件。所有原始下载仅存工作区外临时目录，不随技能入库。

全文：[Nature Aging 文章页](https://www.nature.com/articles/s43587-026-01163-6)；[期刊 PDF](https://www.nature.com/articles/s43587-026-01163-6.pdf)。HTML 含完整 Results、Discussion、Methods、Data availability、Code availability、Competing interests。网页工具曾无法打开出版社页，但直接公开 HTTP 下载成功；无需订阅或登录。

## PDF 附件

| 附件 | 打开方式与内容 | SHA-256 |
|---|---|---|
| [MOESM1：Supplementary Information（Fig. S1–S4、Table S1–S9）](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM1_ESM.pdf) | 全文本解析及图像检查；Fig. S1 富集、S2 每年龄差年的死亡关联、S3 Whitehall II 预测年龄散点、S4 C-index；Table S1–S9 为各组人口学/生活方式/随访分布。列为国家和 Overall（N），行含 Age、sex、教育、BMI、饮酒、吸烟、活动、饮食、事件；没有个人时钟输入/输出。 | `d9f3bd8cde29c101b98c50a22fd387ac70e0545bc7dc4d6fb60679e26c25a5a5` |
| [MOESM2：Reporting Summary](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM2_ESM.pdf) | 3页扫描PDF，经本地OCR读取全部页；研究设计、软件、样本选择、数据申请与伦理，无合成年龄例子。 | `bbdc87ec76375b7d60ab230507563acd599eb43957a2f5939a4338ab387253d9` |
| [MOESM3：Peer Review File](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM3_ESM.pdf) | 全文解析；审稿人明确追问 Global 的非标准化均值、绝对年龄偏差、代码及数据可复现性；作者澄清年龄与年龄差分开计算。无个人五时钟年龄及 Global 对照。 | `6e41d65e1d7d573ef5375b0f7671eda76b9870397cdb9b6d47de2fb313ac9b1d` |

## 全部 Source Data 工作簿

每个工作簿均解包解析全部工作表单元格；下列 sheet 名按 workbook relationships 精确对应，避免将文件字典序误认作表顺序。按内容记录：beta/Asso/HR 是关联系数而不是五个年龄的合成权重，Mean (SD) age gap 也不是个人预测年龄。

### MOESM4 — [Source Data Fig. 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM4_ESM.xlsx)

SHA-256：`656f00e907ce83eb2374c985d939fa3029b662a48b4f3bd3ed07054462623a2a`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| Figure2A | 8 | Study；Training population (n)；Training age (range)；Somascan version*；N proteins in model；Correlation with chronological age in EPIC；Mean (SD) age gap in EPIC |
| Figure2B | 0 | 无非空数值单元格；不能提取个人输入输出 |
| Figure2C | 7 | Tanaka；Oh；Sathyan；Lehallier；Wang；Global |
| Figure2D | 1593 | Tanaka；Wang；Sathyan；Lehallier；Oh |
| Figure2E | 50 | Description；Category；-Log10P_Global；-Log10P_Tanaka；-Log10P_Lehallier；-Log10P_Sathyan；-Log10P_Oh；-Log10P_Wang |

### MOESM5 — [Source Data Fig. 3](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM5_ESM.xlsx)

SHA-256：`8e5a51ff945129d8b2d09f5395816a07b8dcbb74c27a207c89765ea565eff7e6`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| Figure3A | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3B | 26 | Tanaka；Lehallier；Sathyan；Oh；Wang；Global |
| Figure3C | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3D | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3E | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3F | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3G | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3H | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3I | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3J | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |
| Figure3K | 7 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj |

### MOESM6 — [Source Data Fig. 4](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM6_ESM.xlsx)

SHA-256：`208d3275ab45ba2db71c19188d87b88ac02a66dee9ec0e4087c7bb1e7e5d8dcf`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureA | 7 | Clock；Asso；LCL；UCL；pval；Asso_adj；LCL_adj；UCL_adj；pval_adj；n；nevent |
| FigureB | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj；outcomenames_adj |
| FigureC | 7 | Clock；Count of Significant Associations with endpoints；Correlations between associations and rate of incidence increase with age |
| Figure4DE | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM7 — [Source Data Fig. 5](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM7_ESM.xlsx)

SHA-256：`917f113bba87fbbeefe3296dbd9a5b19631ddd5314fb07b12b6f52a47d00dc14`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureA-F | 7 | Clock；beta2；beta3；beta4；beta5；pval2；pval3；pval4；pval5；LCL2；LCL3；LCL4；LCL5；UCL2；UCL3；UCL4；UCL5 |
| FigureG | 7 | Clock；beta；pval；SE；LCL；UCL；n |
| FigureH | 7 | Alcohol consumption；BMI；Current smoker；Physical activity (METs)；Healthy diet score；High education level |

### MOESM8 — [Source Data Fig. 6](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM8_ESM.xlsx)

SHA-256：`a4b9db07b5f6b296e721bbeccedf5b4647697e1205c169f5ed5365cbe69eb9ec`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| Figure6A | 14 | Clock；r；pval；MAE；mean(Agegap)；sd(Agegap)；N_outliers(5SD)；r_num |
| Figure6B_effectsize | 26 | Conventional；Organismal；Brain；Adipose；Artery；Immune；Heart；Intestine；Kidney；Liver；Lung；Muscle；Pancreas |
| Figure6B_pvalue | 26 | Conventional；Organismal；Brain；Adipose；Artery；Immune；Heart；Intestine；Kidney；Liver；Lung；Muscle；Pancreas |
| Figure6C | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6D | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6E | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6F | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6G | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6H | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure6I | 14 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；HRest；HR (95% CI) |
| Figure 6J | 8 | concordance；2.5000000000000001E-2；0.97499999999999998 |

### MOESM9 — [Source Data Extended Data Fig. 1](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM9_ESM.xlsx)

SHA-256：`7d53da76a5eda5a36ab1e0e51ec7d776e929f8b1cce0fd311e1a84185a0a8ac6`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS4A | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj |
| FigureS4BC | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM10 — [Source Data Extended Data Fig. 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM10_ESM.xlsx)

SHA-256：`ffb030a7a5dbb2bdb3db5395940213210e6a030302d614d3e18c8088150394df`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS5A | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj |
| Sheet2 | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM11 — [Source Data Extended Data Fig. 3](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM11_ESM.xlsx)

SHA-256：`fed96e08da1d6e614f4c348e72fa77ca959ba5f26d211385944a87381a2a85d2`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS6A | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj |
| FigureS6BC | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM12 — [Source Data Extended Data Fig. 4](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM12_ESM.xlsx)

SHA-256：`13fe89d4929c8e4457050f288887834480f5bc606d69cf746ed2a267f2f88abc`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS7A | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj |
| FigureS7BC | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM13 — [Source Data Extended Data Fig. 5](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM13_ESM.xlsx)

SHA-256：`1d221827e445a12d7e9f535eab36aef8919d91286e8c989952ac283fe6d457e3`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS8A | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj |
| FigureS8BC | 23 | outcomenames；Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；CPRDdisease；Beta_G；Rsqu_G；cluster；MedianAgefirst |

### MOESM14 — [Source Data Extended Data Fig. 6](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM14_ESM.xlsx)

SHA-256：`28a4b20454d728baf70533b2aa57859935201381e858d55a4cf85a4c64c73c64`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS10 | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj；outcome_adj；outcomenames_adj |

### MOESM15 — [Source Data Extended Data Fig. 7](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM15_ESM.xlsx)

SHA-256：`09ce6c9153f05f7c997cfd1c571c1825e34552080baeed029298c3f2df5ea7dc`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS9 | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj；outcome_adj；outcomenames_adj |

### MOESM16 — [Source Data Extended Data Fig. 8](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM16_ESM.xlsx)

SHA-256：`853ab03de3f0698f51c7325ccd9cb57aee9680e9869f7342c43e33ede659f815`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| FigureS11 | 26 | Clock；beta；Asso；pval；SE；LCL；UCL；n；nevent；FDR；outcome；outcomenames；Clock_adj；beta_adj；Asso_adj；pval_adj；SE_adj；LCL_adj；UCL_adj；n_adj；nevent_adj；FDR_adj；outcome_adj；outcomenames_adj |

### MOESM17 — [Source Data Extended Data Fig. 9](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM17_ESM.xlsx)

SHA-256：`d4b4f51ecd19508ee6414bd1eef16a64116f70a21af8b1c563af080f625c6152`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| Sheet1 | 14 | Conventional；Organismal；Brain；Adipose；Artery；Immune；Heart；Intestine；Kidney；Liver；Lung；Muscle；Pancreas |

### MOESM18 — [Source Data Extended Data Fig. 10](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-026-01163-6/MediaObjects/43587_2026_1163_MOESM18_ESM.xlsx)

SHA-256：`89a968fd49762816837c7c60a3fe74403e03f57c847a0167057bb4bd12a05b89`

| sheet | 非空行数 | 列名或首行 |
|---|---:|---|
| Sheet1 | 24 | HR；lower_bound of CI；upper_bound of CI；P value |

## 代码与数据

- 已克隆 [Global-proteomic-age](https://github.com/oliverrobinson2025/Global-proteomic-age)，commit `26d72f45574d1ab9778669f1b0dba6754a3215a9`。检查 README、所有编号分析脚本的输入/输出和 Global 计算段，以及仓库附带 capsule-9351031-code.zip（分析脚本、LICENSE、organage 调用脚本）。没有个人时钟预测结果CSV，生成结果保存在作者数据平台。归档 ZIP 使用旧名 Consensus（注释明确说明发表时改名 Global）及 Conventional（Oh）；同样对五项 Predicted_Age 求和除以 5。部分 Source Data 仍保留 Consensus 标签。
- 已克隆并检查 [organage](https://github.com/hamiltonoh/organage)，commit `59303fd0dccc191be1ff34bf0bbf5efd8b90387a`；README、示例/测试及模型接口针对 Oh 的 conventional、organismal、器官模型。该软件不提供本论文其余四个时钟与 Global 配对结果，未运行原始蛋白组训练/推断。
- 已打开 [EPIC 数据访问页](https://epic.iarc.fr/access/)；数据需研究提案和审批，不是开放下载的个体数据。本技能无需该数据，未提交申请，也没有声称重跑完整 EPIC 队列。
- 文章没有为 Global 合成另列 Zenodo、OSF 或开放个体数据存档；未从无关项目替代输入。

## 可行性结论

对五项既有预测年龄求平均所需的全部权重明确完整，可创建技能。没有可用于个人 Global 预测年龄的打印数值配对案例，validation=draft。上游基础时钟系数及队列校正不是本技能输入合同的一部分，不据此声称实现原始蛋白到年龄的完整流程。
