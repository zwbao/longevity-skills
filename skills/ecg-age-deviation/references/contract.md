# 产品合同与可行性核查

1. 用户提供本文 ECGFounder + ElasticNet 方法已经算出的原始预测年龄（未经年龄偏倚校正）和同一次 ECG 检查时的实足年龄，并保留导联配置、模型版本和检查日期。技能不处理 ECG 图片或波形，也不把其他模型年龄自动接入。
2. 技能所需公开定义与唯一计算阈值已从正文和公开代码核查，运行时无需联网或参考队列；公开材料由开发流程核查，用户不需提供。
3. 报告只输出原始有符号偏差、绝对偏差及研究高偏差分档。不输出校正后 age acceleration、疾病诊断、富集倍数、个人患病或死亡概率，也不推导治疗目标。

流水线任务已经授权以上个人年龄后处理范围，无额外审批步骤。

## 参数与来源

来源：Aydogdu 等，medRxiv 2026，DOI 10.64898/2026.06.05.26354974，v1 于 2026-06-08 发布；预印本，未经同行评审。

| 计算项 | 完整定义 | 原始位置 |
| --- | --- | --- |
| 有符号偏差 | 原始预测年龄减检查时实足年龄 | Methods / Age Deviation and Age Acceleration；代码 `03_age_acceleration.py`，`run_high_error_analysis` |
| 绝对偏差 | 上述差值取绝对值 | Results / Cross-cohort conduction analysis supports absolute age deviation as a universal risk marker；同一代码函数 |
| 高偏差 | 绝对偏差严格大于15年，等于时不属于高偏差 | Methods / High-Error Patient Analysis；代码 `HIGH_ERROR_THRESHOLD = 15` 和 `abs_residual > HIGH_ERROR_THRESHOLD` |

阈值的原文：

> Patients with absolute age deviation exceeding 15 years were classified as “high-error” cases.

实现没有额外回归系数、截距、缩放或查表依赖。`presets.py` 是计算定义与界值的唯一实现处。

## 不混用两种残差

正文 Methods 明确区分原始 deviation 与健康训练集 OLS 校正后的 acceleration。作者 `run_high_error_analysis` 分别生成 `predicted_age`、`age_deviation`、`age_acceleration`，随后对 **age_deviation** 取绝对值并分档。本技能按这一步实现，不需要 OLS 斜率或截距。

年龄预测本身需要特征提取权重、ElasticNet 拟合系数和特征标准化参数；这些不属于本合同。ECG_age 克隆仅见训练/分析脚本及工作流图，未见冻结的年龄回归模型或个体预测结果文件。ECGFounder 的公开基础权重存在，不等于本文已拟合年龄模型。不能因此声称已经复现 ECG 到年龄的全流程，也不从基础权重或研究汇总量反推参数。

报告强调不同训练队列、模型版本、导联配置或校正方式的年龄不可互换。原始差值包含回归趋中偏倚；绝对偏差的预后作用还需进一步验证，不能套用校正后 acceleration 的死亡风险比。

## 输入与实现选择

- 时间单位为年 `a`。`mo` 的换算因子为1/12，和仓库单位表一致；岁、年、years等同义单位由 skillkit 规范化。命令行 `--age` 固定为岁。
- 原始预测年龄允许[-50,150]，实足年龄允许[0,120]。这是明确声明的录入防错范围，不是论文系数、临床阈值或作者验证范围；线性预测可能小于零，不截断。
- 对未满18岁或超过100岁附适用性提示；18岁是本产品的审慎提示界，非论文推导常数；100岁对应论文对高龄资料的处理，仍不等于其验证充分。
- 没有 modifiable inputs：实足年龄和已生成的时钟读数不是直接可操作的生活方式输入，所以不提供 `--targets` 或 levers.json。
- 不伪造 LOINC，不把其他技能的生物年龄标成 `output_of`。当前 schema 没有 `data_type` 字段，因此所需数据类型在合同中说明为“已有心电模型输出”，并非普通化验输入。
- 不接受性别作为计算输入；上游年龄模型可能已使用性别，本后处理无需再加一次。

## 复现边界

全文、补充表S1–S3、图S1–S5图注和公开分析脚本未提供可直接代入本合同的个人年龄对及其打印结果。图S3呈现分布/富集分析，没有可用于本合同的个体输入输出；嵌入图片直接获取受阻，图内像素标注未核实，因此不声称已全面排除图内存在示例。

先编写了 `tests/test_manifest.py`：核对印出的15年阈值，再用明确标记为合成数据的年龄对检验等于界值、界值两侧及正负两个方向。正常输入结果断言的15来自论文阈值；这些不是论文个例复现，validation与inputs_status均为draft，不添加虚构的validation.examples。

正文的S3富集倍数与补充文件图注不同，见claims.md。没有运行整个队列、重训模型、复现富集倍数或生存分析，也没有推导任何更精确常数。

边界: 这是预印本的研究性年龄偏差读出，不是心血管疾病诊断、个人死亡风险或治疗目标；负偏差不等于更健康，未超过界值不排除疾病，不能据此开始或停用药物。
