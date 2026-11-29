# 证据与材料核对

## 研究、样本、物种、利益冲突

研究设计：人类纵向电子病历模型开发与验证研究，使用观察性队列。
PubMed 标为 journal article，正式全文是原创研究，非综述、非随机试验。
清单 evidence=method；疾病及死亡结果为关联，不能作为干预因果效应。

物种：人（human，Homo sapiens）；没有本文新开展的动物或细胞实验。

全部分析队列（Figure 1C、正文 Methods、Results）：

- 队列一 UK Biobank：320,891 人；训练 224,623、验证 32,094、测试 64,174。
- 队列二 CPRD Aurum：4,728,376 人，外部验证；从 31,042,696 人源数据库按规则筛选。
- 队列三 CPRD 轨迹子队列：2,054,608 人，是队列二子集，不另加为独立参与者。
- 队列四 CPRD eFI 比较队列：353,614 人；来自有 eFI 的 1,587,361 人，按相同年龄及登记标准筛选；比较模型按 80%/20% 分割。
- 疾病轨迹对照为相应年龄窗口中未患该种疾病者，不是另招募的独立对照。各疾病、各年龄窗口分母不同，见 Figure 4 与附图 21–49，不将这些分母相加。

利益冲突（正文第 13 页）：KR 报告其机构获 NIHR、MRC、British Heart Foundation、EU、Roche、Novo Nordisk Oxford Big Data Partnership 资助；Lucem Health 许可/版税、Radcliffe Cardiology 讲者费、Heart 主编报酬及 Medtronic 顾问活动。SR 报告 MRC/Oxford University Hospitals NHS Trust 机构支持、Lucem Health 咨询费及 BMJ Heart 酬金。ZF 报告 British Heart Foundation 资助。MN 报告 AstraZeneca、Nemysis、Albus Health 费用补偿/酬金及 Heart 统计顾问角色。AC 报告 NIHR 各项目与 HDR UK 支持、Geras Centre 咨询、澳新老年医学会会议支持，以及试验、指南、资助与学术委员会角色；AC 主导比较工具 eFI 的开发与英国实施，向 EHR 供应商免费许可，以不向 NHS 最终用户加价为条件。其他作者声明无利益冲突。本文 Funding 为 None，不等于所有作者无其他资助。

## 版本与访问

核对日期：2026-11-30。没有用户所述的本地图书馆缓存目录。

- [DOI](https://doi.org/10.1016/j.landig.2026.101060)及 Lancet fulltext/abstract 页面已尝试，返回反自动化页面；ScienceDirect 和其 Jina 版本也返回验证页，不能把这些响应当全文。
- 已成功读取[牛津 ORA 文章页](https://ora.ox.ac.uk/objects/uuid:40645978-acd3-4e8b-ac66-11bbfd0c450a)及其标明 Version of record 的[正式 PDF](https://ora.ox.ac.uk/objects/uuid:40645978-acd3-4e8b-ac66-11bbfd0c450a/files/rwh246w15d)。正文实际印刷页 1–14。
- 已下载并打开 Elsevier CDN 的[完整 Supplementary appendix](https://ars.els-cdn.com/content/image/1-s2.0-S258975002600083X-mmc1.pdf)，共 102 个 PDF 页面，含封面及印刷页 1–101；附表 23 图像与文本交叉核对。正文所指的 eMethods、附表、附图和报告规范在此文件中；不是仅凭摘要或目录断言参数缺失。
- 由于出版社 HTML 验证页，未能独立从其网页枚举额外附件；在已读取的正式全文、完整附录及作者仓库中，未发现另行发布的 xlsx、Zenodo 或 OSF 数据链接。不据此断言其他文件不存在。
- 已克隆并读取[作者 ClinicalAge 仓库](https://github.com/SereneLian/ClinicalAge)，固定核对提交 `71b2c1a55032a755b50b797896e8c9145c98ed1f`：README、训练/推理脚本、数据预处理、轨迹分析及轨迹解释 notebooks，另查关联分析脚本。仓库没有随附受限人群数据，README 明确说明原词表和权重不公开。
- CPRD 和 UK Biobank 数据仅经各自申请流程获取，本文不是公开发布的个体数据集；分档器不需要这些数据。

年份：ORA 正式 PDF 首页、附录封面均为 2026；出版社 API coredata 写 Available online 12 November 2026；Crossref 为 2026-11、未给卷期。输入材料/PubMed 的 2027-08-12 与上述原始来源不一致。依“未编卷期用在线年”的规则，skill.json、登记、说明与报告统一用 2026，保留差异记录。

## 四列核对

| 论文声称什么 | 补充材料实际有什么 | 作者代码实际算什么 | 同名或相近项目 |
| --- | --- | --- | --- |
| 从纵向 EHR 预测 ClinicalAge gap | Methods 1–3（页3–7）给词元流程、网络结构与训练超参数；不是训练后的参数张量 | run_ehr_age_train.py / run_ehr_age_inference.py 需要外部词表及已训练模型，路径为占位值 | 不将其他名为 clinical age 的年龄指标视为本模型 |
| 以 PhenoAge 作为参考 | Methods 4–5（页8）列九种血检和 UKB Field IDs，描述质控与既有方法引用 | data_process.ipynb 做训练前处理；README 引另一篇 PhenoAge 方法，不等于可用血检直接生成本文 ClinicalAge | PhenoAge 是参考目标，不是本模型输出；KDM、GrimAge 也不可替换 |
| 六个年龄节点分四组 | Table 23（页67）给三行边界和六个年龄列，所有分档常数齐全 | trajectory_analyses.ipynb 对有效随访者算均值与样本 SD，pd.cut 默认右端包含，标签0–3；展示时对应论文1–4组，表格随后 round(3) | 本技能 clinicalage-gap-category 只冻结这张表，不声明实现 ClinicalAge transformer |
| 与功能、血检和结局相关 | Tables 1–22、Figures 1–49 给定义、效应与队列图；不是个人风险模型的完整基线函数 | metrics_age_biomarker、metrics_diease、metrics_survival 等在受限队列上估计群体关联 | 不是个人死亡概率或干预效应计算器 |

## 补充材料定位与列名

已打开的同一 appendix 文件包含：

| 材料 | 页码 | 核对到的结构/列名 |
| --- | --- | --- |
| Methods 1–3 | 3–7 | EHR processing、Model Architecture、Training Procedure；配置字段与优化超参数 |
| Methods 4–6 | 8–9 | Biomarkers / UKB FID；质控、PhenoAge引用和功能测量定义 |
| Methods 7–12 | 10–13 | 疾病定义、软件版本、敏感性分析、残差检查、样本代表性、个体轨迹描述 |
| Table 1 | 14–16 | Type of deficit / Item / Trait / Field ID / Categories / Coding in Frailty Index |
| Tables 2–3 | 17–18 | Functional Biomarker / Field ID / Category；Biomarkers / Source / Field ID |
| Tables 4–5 | 19–51 | Cancer / ICD code / Source；Chronic diseases / Medcode/IDC/Procedure code / Source |
| Table 6 | 52 | CPRD FI baseline information，人口学、体检、吸烟、族群行 |
| Tables 7–8 | 53–54 | Subgroup / ClinicalAge Median / Q1 / Q3 / IQR；数值为gap分布，表头简写 |
| Tables 9–10 | 55–57 | Biomarker / (Standardized) Beta / P-value / SE / CI Lower / CI Upper / N / Percentage |
| Tables 11–16 | 58–63 | Disease / HR / HR lower / HR upper / z / p；UKB/CPRD、模型3/4及Fine–Gray |
| Tables 17–19 | 64–65 | Task或Model / Models / HR / HR lower 95% / HR upper 95% / p-value 等 |
| Tables 20–22 | 65–66 | Model / C-index / 95% CI lower / upper / Calib slope / Calib intercept |
| Table 23 | 67 | Threshold；40、45、50、55、60、65；Mean-std、Mean、Mean+std、Number of Participants reminded |
| Figures 1–49 | 68–96 | 一致性、分布、森林图、生存曲线、校准、轨迹与疾病特异曲线 |
| Protocols 1–2 | 97–101 | TRIPOD AI 与 CODE-EHR 检查清单 |

原模型缺少的是词表与训练权重，不是上述分档所需的三个切点。
本技能验证不使用队列中位数相减伪造个人例子，也不从轨迹图估读未标注的个体数值。
