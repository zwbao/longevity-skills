# 证据与资料核对

论文为 Twohig 等，*Stochastic Morphodynamics of the Human Aorta Across the Lifespan*，medRxiv 2026，DOI 10.64898/2026.06.05.26355015，v2（2026-06-16）。预印本，未经同行评审。作者包括 Kelly C. Twohig、Michael Mansour、Joseph A. Pugar、Karen Yuan、Nhung Nguyen、Luka Pocivavsek、Andrei A. Klishin。公开仓库 README 沿用不含 Nguyen 的旧署名，本技能元数据按 v2。

- **研究设计**：回顾性采集的横断面影像，按年龄和性别拟合参考模型；另有留出随访扫描和独立夹层影像检验。主要结论为横断面年龄关联，不是干预或个人长期轨迹的因果模型。
- **物种**：人（human，Homo sapiens）。没有本文自己的动物或细胞实验；引言中其他研究的物种不列为本文物种。
- **利益冲突**：文章页声明无竞争性利益。资助包括 NIH NHLBI R01-HL159205、MSTP T32-GM007281；数据使用协议涉及 Medtronic 与 W. L. Gore，不把数据供应关系误写为没有供应关系。
- **参考样本**：311 人，女性 137、男性 174；首张扫描用于拟合。附录 C 写 4–99 岁；摘要写 infancy，采用附录明确的范围。创伤中心及儿童创伤中心来源，2010–2023 年；排除主动脉病变和结缔组织病史，未按高血压、吸烟等危险因素筛除。参考样本黑人比例女性 78.8%、男性 64.9%。
- **纵向验证**：轴向分辨率资料齐全的多扫描患者 113 人，36 人扫描间分辨率差超过 1 mm，保留 77 人（女 20、男 57）用于主要纵向分析；附录 C 记总计 388 张扫描。II.A 采用大于 1 mm 排除，附录 K 末段写小于 1 mm 保留，边界文字并非完全一致；本技能不执行纵向筛选。
- **主要病理样本**：II.A 最终分析为 156 张术前扫描：急性 86（女 23、男 63），慢性 70（女 35、男 35）。这里是扫描数，不能写成独立人数。急性定义为诊断后 14 天内，慢性为超过 90 天；不在本技能中分类慢性程度。
- **来源组与差异**：附录 B 列急性来源 GORE TAG 08-01：40 扫描/33 人（女 10、男 23）；Medtronic：41/38（女 7、男 31）；芝加哥 CARES：18/13（女 5、男 8）；慢性 CARES：57/23（女 10、男 13）。这些来源扫描数与 II.A 最终 86/70 不相同；公开笔记本另载入 additional_processed_chronics.xlsx，不能把来源数与最终分析数强行合并为同一口径。
- **其他子集**：附录 E 的曲折指数比较仅含 264 正常、28 急性、53 慢性，不能挪用为主模型样本数或性能。

| 论文声称 | 附录/表格实际提供 | 作者仓库实际实现 | 同名或相关项目的区别 |
| --- | --- | --- | --- |
| 年龄相关漂移与异方差 | 表 I 的五组模型参数；式 (5)、(9)–(11)；附录 F 估计推导、G/H 模型选择、I 简化模型 | drift_diffusion_model.py 提供均值/标准差；analysis.ipynb 保存完整精度参数 | 不是 DNAm/蛋白组时钟，不输出生物年龄 |
| 大小分性别、19 岁分段，形状男女共用 | III.A、Fig.3/5；G/H 讨论备选 46 岁形状切点但选择单段 | 笔记本 A_dK_models 保存男女大小与 All_single 形状 | 未采用备用模型的参数 |
| 两指标联合偏离识别夹层 | II.E、表 II/III；阈值为自由度 2 的卡方上尾 | multivariate_outlier_detection.py 使用对角协方差、马氏距离、chi2.sf | 不是临床风险方程，不给未来风险或手术切点 |
| 正常形态可归一化 | II.B 印总体均值 243.2 cm² 和 0.0017 | helper_functions.py 先按 Mesh/Partition_Prefactor 的 KY 参考组逐尺度归一化，再按 Scan_ID 聚合 | 不等同于所有原始值直接除总体均值；本技能只接收处理后的两个坐标 |
| 形状比曲折指数更有鉴别信息 | 附录 E、表 V/VI 用另一子集 | 笔记本引用作者本地 Final_Data.xlsx 来补 Tortuosity_Index，该文件未发布于此 commit | 本技能不实现曲折指数或三变量模型；不影响已公布的两坐标参数 |
| 可用随访检验参考分布 | 附录 J/K、Fig.9–14；表 VII 分辨率敏感性 | 作者代码有跟踪与分辨率分析；std_trajectory 带数值下限 | 本技能不运行再训练或噪声校正，不为模型域外年龄添加任意方差下限 |
| 与既往动态形态方法互补 | 参考文献 47 为腹主动脉术后 Z-SINDy | 本仓库为 stochastic-normals | 不是 Z-SINDy，也不是腹主动脉术后个体轨迹模型 |

表 II 急性联合异常比例为女 0.96、男 0.94，慢性两性 1.00；Fig.4 报急性 95.7%/93.7%，III.B 文本为 95.6%/93.6%，存在末位表述差异。所有这些均为群体检出统计，不出现在个人报告中，也未作为已复现测试。表 III 为疾病组中位 d²，不是单个患者的示例输入—输出。

## 已打开的表与字段

所有表在 v2 PDF 内，无另列未下载的期刊附件。

| 表 | 字段/内容 | 技能用途 |
| --- | --- | --- |
| I，p.4 | Female/Male、Child/Adult、Ã、δK̃；x0、t0、β、α | 核对完整精度参数 |
| II，p.7 | Model；女性及男性各 Normal/Acute/Chronic 的异常比例 | 研究背景，不作为个人概率 |
| III，p.7 | Female/Male × Acute/Chronic；Ã、δK̃、联合的中位 d² | 无个人输入，不能作个人复现 |
| IV，p.10 | 年龄十岁组、Female、Male，合计 137/174 | 核对参考人口结构 |
| V，p.12 | 各单变量/双变量/三变量模型；Normal/Acute/Chronic，分性别 | 曲折指数子集，未采用 |
| VI，p.12 | 性别/疾病组 × 各形态组合的中位 d² | 曲折指数子集，未采用 |
| VII，p.18 | x0、t0、β、α 的百分比变化；大小分性别/年龄与共用形状 | 分辨率敏感性，不是执行参数 |

## 公开代码和数据清单

固定来源：[commit 152fb7ec4b92f7a628c38a7b6141df5c8a8a4a18](https://github.com/SurgBioMech/stochastic-normals/tree/152fb7ec4b92f7a628c38a7b6141df5c8a8a4a18)。资料仅在临时目录检查，不打包真实患者行或作者整个仓库。

- `code/analysis.ipynb`：读取代码及保存输出，cell 42/43 提供执行参数；笔记本有 Windows 本地路径，未声称可原样全量运行。
- `code/drift_diffusion_model.py`、`multivariate_outlier_detection.py`、`helper_functions.py`：已核对参考矩、距离、显著性和归一化流程；其他优化/简化模型与绘图模块不参与个人读出。
- `data/unprocessed_data.csv`：5976 行；Patient_ID、Scan_ID、ScanNumber、Mesh、Partition_Prefactor、SurfaceArea、IntGaussian_Fluct。
- `data/meta.xlsx`：UC_PEDS、UC_NORMAL_T、UC_TEVAR、MEDTRONIC、GORE_801；各含 Patient_ID、Scan_ID、Label、Sex、Age、Race、Preop、Days_From_Proc、Chronicity 或 Chronicity_Proc 等。
- `data/additional_processed_chronics.xlsx`：逐张检查其有数据的工作表，核心 `pre-op_A_dK` 含 Age_at_Scan、IntGaussian_Fluct_mean/std、IntGaussian_Fluct_Norm_mean/std、SurfaceArea_mean/std、SurfaceArea_Norm_mean/std；其他页包括 pre-op_subset、pre-op_all、Sheet1、KK38，及按 Age/Months/Days 分别绘制 A/dK 的页。列名集合和工作簿 sheet 清单已检查，不将内部派生表当成独立人群。
- `data/mean_diameter.csv`：1633 行；Scan_ID、Mean_Diameter。
- `data/sip_z_spacing_KY.csv`、`sip_z_spacing_SA.csv`：377/53 行；sip_file、z_spacing_mm、note。
- `figs/Fig_1.pdf` 至 `Fig_14.pdf`：对应论文图，图注和数值已在全文读取；没有把曲线目测取点伪装为印刷示例。

## 验证结论

II.E 的 χ² 阈值可复现，但不验证全部个人计算链。代码完整精度参数已与表 I 核对，无缺失系数；未找到完整的个人年龄/性别/两个坐标/d² 配对印刷示例。技能保留 draft 和阈值示例，不以合成测试冒充论文复现，也不把公开数据可以重训解释为已完成队列复现。
