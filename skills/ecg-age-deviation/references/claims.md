# 证据与实现核对

论文：Aydogdu 等，medRxiv 2026，10.64898/2026.06.05.26354974，v1。预印本，未经同行评审。

**研究设计**：两个既有人群队列的回顾性观察研究，含横断面的疾病关联和MIMIC死亡随访；不是随机试验。技能的个人读出为已生成年龄的确定性后处理。

**全部样本组与分母**：PTB-XL原始21,837条/18,885人；成功提取21,799条，剔除缺失及超过100岁的记录后21,505条/18,611人，其中健康9,407条、疾病12,098条。健康训练7,503条、测试1,904条。Figure 4a报告非传导异常疾病组7,806条，与9,407条健康记录比较。MIMIC-IV-ECG合并后798,023条，健康127,742条/60,181人，Figure 6a测试25,563条。死亡分析每人首份ECG，160,493人、26,902事件；年龄亚组<65岁100,085人、65–75岁27,327人、≥75岁33,081人。Methods报传导标记127,462条；Results中的比较是127,237条传导异常与543,413条非传导疾病记录，不能把这些不同分析分母当成同一组。研究没有单独的药物干预/对照臂。

**物种**：人（human）；本文没有新增动物实验或细胞实验。

**利益冲突**：文章摘要页Competing Interest Statement声明无利益冲突。致谢/资金声明提到Helmholtz Validation Fund、计算支持来自TRUBA和MDC；未把资助等同于利益冲突。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 相关但不是同一项目/量 |
| --- | --- | --- | --- |
| 原始心电预测年龄与实足年龄之差，可取绝对值标记两方向异常 | S3为分布及高误差组疾病富集图注 | `03_age_acceleration.py::run_high_error_analysis`直接算原始差值和绝对值，严格>15 | 校正后age acceleration是另一残差，不能用作原始预测年龄 |
| 疾病关联与全因死亡主要使用年龄校正后指标 | S1为landmark表；S2为C-index模型对比 | 模型先在健康训练集上拟合OLS，死亡脚本还拟合Cox模型 | 本技能不估计OLS系数、HR或个体生存概率 |
| 完全左束支阻滞和起搏节律在高误差组富集 | S3图注CLBBB 9.44×、PACE 5.82× | 脚本计算组内诊断比例之比及Fisher检验/FDR；实际输出CSV未随仓库提交 | 正文为7.05和4.34倍，与图注不同；不能择一个作个人风险 |
| 不同导联配置保留部分关联信号 | S4为性别与导联性能对比 | 各导联配置分别训练回归；6导联平均各肢体导联嵌入 | 真实穿戴设备并不等于从临床12导联裁切的实验配置 |
| 传导形态混淆不能靠追加特征消除 | S2比较嵌入、追加任务概率、追加疾病标签 | `04_supplementary.py`重新拟合不同特征模型 | ECGFounder是基础特征模型，不是冻结的ECG_age年龄回归器 |
| 简单线性校正已充分 | S5比较线性、二次与样条残差斜率 | 脚本拟合并比较校正器 | 偏差绝对值的15年分组仍使用未校正差值 |

## 已打开的材料与文件

核查日期：2026-12-04（执行环境日期）。无配置的图书馆缓存目录，未把论文缓存或上游源文件复制到仓库。

- [文章页](https://www.medrxiv.org/content/10.64898/2026.06.05.26354974v1)、[全文](https://www.medrxiv.org/content/10.64898/2026.06.05.26354974v1.full)、[补充目录](https://www.medrxiv.org/content/10.64898/2026.06.05.26354974v1.supplementary-material)、[Data/Code页](https://www.medrxiv.org/content/10.64898/2026.06.05.26354974v1.external-links)：直接访问被Cloudflare阻挡，经web-access允许的Jina文本读取拿到正文、声明和链接。正文Methods已读完，未只依据搜索摘要。
- 补充目录列出一个文件，标为`supplements/354974_file02.docx`，实际地址为[media-1.docx](https://www.medrxiv.org/content/medrxiv/early/2026/06/08/2026.06.05.26354974/DC1/embed/media-1.docx?download=true)。原始下载被阻挡；Jina对该DOCX成功转换为6页材料文本，已逐表/逐图注读取。不是“下载失败所以里面没有参数”。没有另外列出的独立Appendix/eMethods/xlsx。
- S1列：Landmark (days)、n patients、n events、HR per year、95% CI、p-value、C-index；是分层随访结果，无个人年龄对。
- S2列：Model、C-index；是模型汇总，无个人年龄对。
- S3列：SCP Code、SCP-ECG Statement Description；是诊断名称表，无年龄系数或个体预测。
- 图S1–S5分别为回归器比较、传导偏倚特征比较、高误差分析、性别分层导联比较、年龄校正器比较；全部图注已读。嵌入图片URL直接读取被阻挡，未声称核实图内像素数字。
- [ECG_age](https://github.com/BIMSBbioinfo/ECG_age)已克隆，commit `f250091777f073ee0056e756c45b0f6e6f47739e`；检查README、脚本目录、年龄训练、偏差及高误差分析、补充分析和死亡分析入口。只有脚本和工作流图；模型、嵌入及预测CSV路径指向运行时数据文件，不是仓库内现成产物。
- [ECGFounder](https://github.com/PKUDigitalHealth/ECGFounder)已克隆，commit `04edac702b61c91face519774ddcc0cd712fef23`；[resnet1d](https://github.com/hsd1503/resnet1d)已克隆，commit `9cccb9f08fde65087272472d0572c2dbe16a8119`。它们提供基础模型/网络实现，不替代本文拟合好的年龄模型。[Hugging Face权重目录](https://huggingface.co/PKUDigitalHealth/ECGFounder/tree/main)已打开，列出12导联和1导联基础权重；本后处理不下载或执行这些权重。
- [PTB-XL v1.0.3](https://physionet.org/content/ptb-xl/1.0.3/)与[MIMIC-IV-ECG v1.0](https://physionet.org/content/mimic-iv-ecg/1.0/)资源页面已打开；后者的临床元数据联接需要受控来源。未下载全量ECG或重跑训练，不声称已复现全队列。论文Data/Code页没有列出额外Zenodo或OSF附件。
- [作者应用入口](https://bioinformatics.mdc-berlin.de/ECGage)跳转到[ECGage应用](https://ecgage.bioinformatics.mdc-berlin.de/)；最终应用未能读取，未提交任何个人资料、没有拿网页输出反推常数。

## 需要保留的差异

1. 正文提到Supplementary Table S6的landmark结果，实际补充文件编号为Table S1；图S3富集倍数亦与正文不同。
2. Figure 4a图注疾病组均差+3.25年、d=0.333，正文为+3.33年、d=0.332。研究汇总不参与个人计算，不在个人报告中选用其中一组数字。
3. 正文部分段落将deviation/acceleration混称，Methods与高误差代码清楚区分；本技能以这两处明确操作定义为准。
4. Supplementary S1图注的模型比较包含健康及疾病记录，不能将其性能直接当作仅健康训练的主模型性能。
5. 15年是高预测误差分析界，不是经前瞻研究验证的临床风险或治疗阈值。未发现本合同可复现个例，不把核对常数升级为“已复现论文”。
