# 来源核查与主张

研究设计：人体观察性微纵向队列/便利样本；预印本v1，未经同行评审。主要分析个人PM暴露偏差与次日活动，PM10为次要探索分析。不是随机试验。

样本：2025年5–10月招募英国89名可步行、年龄≥50岁且可上网的成年人；1人退出、1人未归还设备，剩87人中67人有有效配对数据，合计304日，年龄50–85岁，25名男性、42名女性，58人在大伦敦。每人监测五个完整日，滞后分析每人最多四条观测；304不是滞后配对数。没有独立对照组、外部验证组或另一个验证队列。

物种：人（human；Homo sapiens为分类学名称，原文描述为adults/participants），没有动物或细胞实验。

利益冲突：原文Competing interests为“The authors declare no competing interests.”。经费来自NIA和NIHR相关项目，作者声明资助方不参与设计、分析、解释或发表决策。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名/相关项目的区别 |
| --- | --- | --- | --- |
| 高于个人平常PM暴露与次日较少LPA、步数关联 | S1列MVPA与步数的线性和二次系数、95%CI及P值，脚注明确IQR缩放 | 本技能冻结S1及Table 2的单结局差值系数 | 不是污染阈值或绝对活动预测模型 |
| 24小时行为构成改变 | Methods S1介绍3个ILR、零替代3.6秒及1000次bootstrap；无完整ILR回归系数 | 本技能不实施CoDA | 不能将四个独立回归结果当作守恒构成 |
| 城市站点分析未检出同样关联 | S2 p.4含DEFRA各结局Coefficient (95% CI)、P-value；其IQR为3.0和5.0 | 本技能拒绝area来源 | 不能用站点浓度代入个人PM系数 |
| 同日关系不明确 | S3 p.5含同日各结局Coefficient (95% CI)、P-value；IQR为2.6和2.8 | 本技能不计算同日结局 | 不是次日模型参数 |
| 从腕部加速度估计活动及步数 | 补表没有原始个体数据 | OxWearables/biobankAccelerometerAnalysis处理活动时长；OxWearables/stepcount处理步数 | 两者是上游测量工具，不是本研究PM混合模型仓库 |

## 打开过的来源

2026-12-03核查：

- [预印本文章与全文](https://www.medrxiv.org/content/10.64898/2026.09.23.26363783v1.full)：直接访问遇Cloudflare；经Jina读取完整正文，并用Europe PMC的PMC13622439全文XML核对表格与方法。
- [Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622439/fullTextXML)：已读，DOI与指定预印本一致。PubMed记录42818530标注Preprint。PMC网页本身遇验证，不以验证页当全文。
- [Supplementary material页面](https://www.medrxiv.org/content/10.64898/2026.09.23.26363783v1.supplementary-material)：列出唯一文件supplements/363783_file03.pdf。
- [六页Supplementary materials PDF](https://www.medrxiv.org/content/medrxiv/early/2026/09/25/2026.09.23.26363783/DC1/embed/media-1.pdf?download=true)：经Jina完整读取，含目录、Methods S1、Tables S1–S3和参考文献，各页均已检查。上述数值转录冻结于presets.py和contract.md；无需运行时再下载。
- [biobankAccelerometerAnalysis](https://github.com/OxWearables/biobankAccelerometerAnalysis)和[stepcount](https://github.com/OxWearables/stepcount)：均克隆并检查README与src；论文用版本分别为7.1.1和3.17.1。本次未运行加速度处理，也没有声称复现原始队列拟合。
- Availability of data and materials明确数据因机构共享限制不公开，可向作者合理申请。正文未给本研究回归分析代码仓库、Zenodo或OSF数据链接；没有发出数据请求。
- 检索发现[同题期刊页面](https://link.springer.com/article/10.1186/s12889-026-30270-7)，显示2026-11-27发表。本次指定DOI是预印本，未混用期刊版参数，也未声称完成期刊版补表核对。该页面仅作版本提示。

论文为CC BY 4.0（Europe PMC许可段），数值及短表格单元格摘录归原作者；本技能为独立公式实现。没有将全文PDF、下载缓存或上游仓库复制进技能。
