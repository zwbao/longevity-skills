# 产品合同与可行性

1. 用户提供自己的当前吸烟状态、每周饮酒天数和是否从不或很少做中等及剧烈运动的问卷答案；不索取儿童虐待经历。可选目标表只比较同一计数。
2. 技能运行时不下载数据。构建时已读取指定预印本v1全文、唯一补充文档、引用的痴呆算法仓库和CMAverse方法说明/源码；计数所需定义均在正文，无需ELSA个体数据、回归系数或基线生存表。
3. 报告只允许给出三个二元项目的分数、总数和目标情景分差。不计算痴呆概率、寿命、创伤影响或干预收益。论文没有提供可直接用于个体绝对风险预测的完整拟合模型与基线生存函数；其队列HR不是个人预测公式。

本合同落实流水线已明确授权的三项行为计数范围。

## 固定方法

来源：Taylor 等，medRxiv，2026，DOI 10.64898/2026.07.07.26357433，
2026-07-09 Version 1。Methods → Mediators，定义段。

| 常数或规则 | 原文位置与依据 | 实现 |
|---|---|---|
| 当前吸烟 | “Smoking was defined as being a current smoker.” | 当前是=1，当前否=0；既往吸烟不自动计入 |
| 频繁饮酒阈值5天 | “Frequent alcohol consumption was defined as drinking 5 or more days a week.” | 每周饮酒天数≥5为1，否则0；仅整数天数 |
| 运动缺乏 | “Physical inactivity was defined as never or rarely doing vigorous or moderate exercise.” | 自报中等和剧烈运动均从不或很少=1；否则0；不新造频次/分钟阈值 |
| 二元项目等权相加 | “Composite measures were developed for cardiovascular risk factors and unfavourable health behaviours by creating a sum score based on the binarized individual mediators.” | 三个是/否指示值相加，各自贡献0或1，无拟合权重 |
| 总分最多3 | Results样本描述写 “a mean health behaviour score of 1/3.” | 3是量表最大项目数；其中1是队列均值，不能当作某人的算例 |

所有计分常数在 `scripts/presets.py`。0/1为正文二元计数的编码，不是另行估计的权重。
饮酒天数上限7是日历约束；年龄18–120为可选成人背景值的软件检查范围，
不是论文的验证范围。单位1表示计数或指示值，不把“天数”换算为连续时间。
不接受饮酒克数、杯数、每月天数、运动分钟等替代量，无可靠换算因子时拒绝。
年龄单位years→a的因子为1；无确定的问卷LOINC映射，未声明LOINC。

运动问法沿用原文类别，保留“很少”的主观性。只知道剧烈运动少而不知道中等运动
情况不足以编码；若两类运动状态不能确认，要求补问，不凭步数推断。
这只是中文题意说明，不宣称问卷翻译经过验证。

## 原研究测量时间与当前读数

正文使用ELSA waves 1–3的资料：吸烟来自合并变量，其他行为采用wave 3，饮酒
缺失时回退wave 2、再wave 1。这里对用户提供的当前状态按同一定义做计数，
不声称恢复原研究波次；不实施队列多重插补，也不以缺项为0。

## 验证结论

`validation.status = draft`，`inputs_status = draft`。
预印本，未经同行评审。已查正文Methods、Results、图注，Supplementary Tables 1–7、
Figures 1–3，dementia_trends_ELSA仓库和CMAverse源码，未发现个人三项输入与总分
同时印出的完整算例。补充表2/3印出的1、0.9、1.0为人群均值，无法当作个人测试期望值。
没有为填充validation而编造患者或将群体均值伪装成个体复现；examples不登记虚假复现。

先写 `tests/test_manifest.py`，再写计算脚本。测试明确标为定义核查：采用打印的5天
阈值和3分量表上限，检查三个条件全满足的合成边界输入；0/1来自二元存在/不存在
定义。它们不声称是论文打印的患者算例。目标测试验证计分差的算术关系，不把自算
结果充作印出的临床预测。缺项、错误单位、范围、非整数、未知字段、冲突重复项、
非法目标与过期结果清除均有测试。无需推导、拟合或从第三方补取任何常数。

## 目标比较

接受 `--targets`，允许部分目标。目标也必须通过skillkit检查。
`levers.json` 使用 `longevity-levers/1`：current、sensitivity、levers、targets、note_zh。
因为模型为离散计数，sensitivity列举每个输入的合法取值与对应总分/分差；
不给一个虚假的连续梯度。各单项目标独立替换当前输入，所有目标另作联合替换。
无目标时仍输出当前值和离散敏感度。
目标变化不等于痴呆风险变化，不推荐增加饮酒，不鼓励把酒集中到更少的天数。

## 获取记录

核查日期：2026-12-03。机器无用户提供的图书馆缓存。原始下载与克隆仅在/tmp，
没有将原始全文、补充文档或队列文件复制入仓库。

- medRxiv [v1文章页](https://www.medrxiv.org/content/10.64898/2026.07.07.26357433v1)、[全文](https://www.medrxiv.org/content/10.64898/2026.07.07.26357433v1.full)、[补充材料目录](https://www.medrxiv.org/content/10.64898/2026.07.07.26357433v1.supplementary-material)：直接请求403；通过Jina读取完整正文和目录。
- [PMC预印本页](https://pmc.ncbi.nlm.nih.gov/articles/PMC13370549/)列PDF，PDF直链返回验证HTML。取得[Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13370549/fullTextXML)，交叉核对DOI、作者、正文定义、数据/代码链接。
- 唯一补充文档：[357433_file03.docx / media-1.docx](https://www.medrxiv.org/content/medrxiv/early/2026/07/09/2026.07.07.26357433/DC1/embed/media-1.docx?download=true)。Jina完整读取12页。Europe PMC supplementaryFiles流在归档尾部超时，但media-1.docx条目已完整收到；解压流到结束，内部DOCX全部ZIP CRC校验通过。逐表读取其原始XML，并查看三个内嵌PNG。没有未读的独立补充文件；未把归档超时误称为补充内容缺失。
- [dementia_trends_ELSA](https://github.com/sahmadiabhari/dementia_trends_ELSA)，克隆并读取README与两份Stata脚本，commit `69c6f06d7f7746563121d6995c675f519820eb1b`。是引用的结局定义与痴呆发病率趋势分析，依赖本地ELSA数据，不包含本文行为计数个人算例。
- [CMAverse overview](https://bs1125.github.io/CMAverse/articles/overview.html)及[源码](https://github.com/BS1125/CMAverse)，commit `b2ce0598ed362ddfa0db8fff5486ee43d3e73f54`。通用联合中介分析实现，不是本文拟合结果；无本文ELSA个人行为算例。
- 数据声明指向[UK Data Service](https://ukdataservice.ac.uk)，access codes SN8346、5050。打开其首页，按这两个编号访问datacatalogue.ukdataservice.ac.uk/studies/study?id=编号均返回Page Not Found；未取得个体数据，未声称复算队列均值。计数不需要这些数据。
- 检索发现同题期刊版DOI `10.1080/20008066.2026.2751268`。本任务锁定上述medRxiv DOI，未移用期刊版新增材料，也未因此升级为reproduced。

报告边界原句：

> 边界: 这是研究定义的行为计数，不是个人痴呆概率、诊断或干预收益；低分不代表无风险，分数变化不能解释为痴呆风险变化；不能据此开始、停止或调整药物。
