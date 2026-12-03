# 方法合同与可行性审计

1. 用户提供同一种颗粒物的个人日均暴露、本人同期日均暴露的平均值及年龄；可选新的日均暴露目标。两种浓度都是真实个人测量，不能用地区空气质量或全样本均值。
2. 技能内置原文表 2、补表 S1 的系数和样本 IQR，不需要运行时联网或申请原始队列；公开加速度计工具仅供方法溯源。
3. 输出相对本人通常暴露的次日 MVPA、LPA、久坐和步数关联差值及固定均值的情景差；不能输出总活动量、个人预测区间、因果收益、寿命或运动处方。

流水线请求已授权上述构建，不另行等待合同确认。来源锁定 DOI 10.64898/2026.09.23.26363783 的 medRxiv v1（2026-09-25），作者 Bloomberg 等。检索也发现同题期刊 DOI 10.1186/s12889-026-30270-7；本次按用户指定的预印本构建，没有用期刊版替代参数，validation 保持 draft。

## 动手前打开的材料

- [medRxiv 文章页](https://www.medrxiv.org/content/10.64898/2026.09.23.26363783v1)：核对作者、预印本状态、数据声明。
- [medRxiv 全文](https://www.medrxiv.org/content/10.64898/2026.09.23.26363783v1.full)：经 Jina 读取全部正文；直连 HTML/PDF 受 Cloudflare 限制。[Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622439/fullTextXML) 成功读取，核对公式和 Tables 1–2。文件仅在 /tmp，未复制到仓库。
- [补充材料目录](https://www.medrxiv.org/content/10.64898/2026.09.23.26363783v1.supplementary-material)：只列出一份 Supplementary materials（363783_file03.pdf），不是假设没有其他文件。
- [六页 Supplementary materials](https://www.medrxiv.org/content/medrxiv/early/2026/09/25/2026.09.23.26363783/DC1/embed/media-1.pdf?download=true)：经 Jina 完整读取。第 2 页 Methods S1（CoDA），第 3 页 Table S1（线性、二次项），第 4 页 Table S2（DEFRA 次日），第 5 页 Table S3（个人暴露同日），第 6 页参考文献。
- 克隆并查看全文点名的 [biobankAccelerometerAnalysis](https://github.com/OxWearables/biobankAccelerometerAnalysis) 和 [stepcount](https://github.com/OxWearables/stepcount) 的 README 及文件结构；检视时 HEAD 分别为 `95e1d790f745bbb5b44112166b522e58a47c485d`、`63bd959c73f29be8d4f177381cd7aff96c47ecd6`。论文实际使用版本分别为 7.1.1、3.17.1。它们是加速度计预处理工具，不是本研究回归模型，未安装或执行预处理，也未把当前 HEAD 当作论文版本。
- Availability of data and materials：本研究数据受机构限制，仅向通讯作者合理申请；全文和补充材料没有发布本研究拟合代码，也没有列出本研究 GitHub、Zenodo、OSF 数据仓库。未联系作者。

表 1 的列为特征与 N(%) / mean(SD) / median(IQR)。表 2 和 S1–S3 的列为结局，以及 PM2.5、PM10 各自的 Coefficient (95% CI)、P-value。S1 的行是 MVPA、MVPA²、Step count、Step count²。S2/S3 的行是 MVPA、LPA、SB、Step count。需要的差值计算参数全部已打开，足以实施 A；不实施缺少 ILR 系数的 CoDA，也不声称复现 Figure 1。

## 公式与常数

`d = daily − usual`，`z = d / IQR`。每个结局 `difference = a*z + b*z²`。

补表 S1 脚注明确：线性项按一个样本 IQR 缩放，二次项按 IQR² 缩放。不能把它们当成每 μg/m³ 的原始系数。表 2 的 LPA 和 SB 是线性模型的每 IQR 差值，二次项 0 来自模型结构，非缺失值补零。

| 模型 | 样本 IQR（μg/m³） | MVPA (a,b) | LPA (a,b) | SB (a,b) | 步数 (a,b) |
|---|---:|---|---|---|---|
| PM2.5 | 2.6 | −4, 1 | −8, 0 | 6, 0 | −580, 97 |
| PM10 | 2.8 | −2, 1 | −8, 0 | 8, 0 | −475, 63 |

IQR：正文 Results 和表 2 脚注。MVPA、步数：S1 第 3 页；LPA、SB：表 2。活动单位分钟/日，步数为步/日。系数均取打印整数，不推断未打印精度。同一人其他条件固定时，截距、随机截距和协变量项在对比中抵消；并非将缺失截距设为零。年龄、性别是原始模型调整项，在该条件差值中不需要重新估计。

## 先写的复现测试

Results 印出通常 PM 为 5.0 μg/m³ 的例子，PM2.5 对比 5.0 与 7.6，PM10 对比 5.0 与 7.8。测试先于脚本写入，期望值来自表 2：PM2.5 的 −3、−8、6 分钟和 −483 步；PM10 的 −8、8 分钟和 −412 步。都是 +1 IQR，对比步数分别由 −580+97 和 −475+63 复现；最大允许误差 0.5 个打印单位，浮点误差不影响。

PM10 MVPA 用 S1 的 −2+1 得 −1 分钟，表 2 印 −2 分钟。未打印未取整系数，也无独立中间量可支持推导；不拟合、不改成 −3 的线性项、不把容差放大来宣称复现。报告、清单及测试均保留该问题。预印本即使部分例子复现仍是 draft。

PM2.5 步数 CI 下限在摘要是 −855、Results 段是 −885、表 2 是 −884；核对后按表 2 引用验证片段，个人输出不使用这些 CI。任意偏差的二次模型 CI 需要项间协方差，文中没有公布；个人预测还需要截距、协变量全表、随机效应和误差参数，均不从有限表格重建。

## 输入单位和范围

仓库 `schema/units.json` 未列 μg/m³，已列 ng/L。使用严格等价的规范单位 ng/L，1 ng/L = 1 μg/m³（1000 L = 1 m³、1000 ng = 1 μg），所以保留设备数字即可，CSV 单位明确为 ng/L。原研究的 7.6、5.0、7.8 因而无需更改。ug/L→ng/L 乘 1000，mg/L→ng/L 乘 1000000，由 skillkit 按清单校验；不把 μg/m³ 静默解析成别的单位，不改共享 schema。ng/m³ 不能按此数值照搬。报告显示惯用 μg/m³；该量始终为空气浓度，不是化验结果。

0–1000 ng/L 是软件输入合理性检查，不是论文的适用区间或安全阈值；浓度不能为负，允许负的个人偏差。论文没有公布全部观测暴露范围，任何较大外推都不能视为已验证。绝对偏差超过一个样本 IQR 时输出提示，该阈值是正文展示尺度，不是临床切点。年龄接受 18–110 岁并在不属于原研究 50–85 岁时提示外推。

## 情景与可复核产物

`--targets` 只改变当天个人浓度；本人同期均值固定，因而目标减当前按 `f(z_target)−f(z_current)` 计算，二次项不能对浓度之差直接套同一个 f。levers.json 包含两项输入的局部导数 `(a+2bz)/IQR`（均值取负号），但均值仅供敏感度审计，不能被设为目标。输出的曲线不是因果响应，不推荐所谓最优暴露或活动安排。
