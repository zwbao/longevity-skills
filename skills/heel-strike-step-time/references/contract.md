# 产品合同与可行性

1. 用户提供个人已有视频标注或步态测量中的一对相邻异侧足跟着地时间，标明为自选或最快舒适步行；可以提供两种条件，年龄和性别仅为背景。
2. 技能离线运行，不取外部队列、不下载姿态模型、不向用户索要论文或补充材料。计算定义来自已读取的 medRxiv v1 正文 Methods / Video-based gait analysis。
3. 报告只输出选定单步的时间差，按条件分别展示。不能自动分析视频、计算空间参数、衰弱分类、寿命或风险概率，不能把一致性回归线当作个人校正模型。

流水线已授权按可复核正文公式构建技能，本合同记录所实现的窄范围。

## 方法与所需常数

来源：[Burch 等，medRxiv，2026，v1 全文](https://www.medrxiv.org/content/10.64898/2026.08.04.26359742v1.full)，Methods / Video-based gait analysis。

原文：

> We calculated step time by measuring the time from ipsilateral heel-strike to contralateral heel-strike.

实现：`step_time_s = next_opposite_heel_strike_s - heel_strike_s`。一侧先着地，下一事件必须是另一只脚着地；从左到右或从右到左均可。这是正文明确列出的时间差，没有截距、拟合权重、参考人群查表或衰弱切点。自选（SS）和最快舒适（FAST）条件分别计算，不能把两条件事件组合成一对。当前支持每条件一对事件，不聚合试次、不估计均值或变异性。

数据前提由提供者确认：相邻、异侧、同一计时起点，不跨越停顿或转身。脚本能检查数值和先后顺序，不能仅凭时间戳验证脚别、事件识别质量或漏步。原始帧号需要测量者依据真实视频时间基准转换，技能不猜帧率。

`scripts/presets.py` 的 `PAIRS` 定义两条件输入；单位以秒存储，毫秒到秒精确乘 0.001。时间戳 0–3600 秒、间隔 (0,10] 秒及背景年龄 18–120 岁均为本实现的输入限制，不是从论文提取的医学阈值。65 岁为 Methods 写明的登记人群招募下限，不冒充研究的观测最小年龄，也不以 120 岁冒充观测最大年龄。

不使用 Figure 2 的 `y=1.02x-0.03`、`y=1.02x–0.01`：它们是同一人群内两种测量的一致性回归，不是作者建立的个人校正算法。不把组均值、R²、MAE、Bland–Altman 界限或 Fried 分档映射成单步时间的个人诊断。

## 可行性核查及访问记录

核查于 2026-12-04，在编写计算脚本前完成。用户说明本机没有图书馆缓存，未复制缓存或全文进仓库。

| 来源 | 实际取得内容及局限 |
|---|---|
| DOI `10.64898/2026.08.04.26359742`、medRxiv v1 文章页/全文页 | 直接访问受 Cloudflare 限制；通过 web-access 的 Jina 公开页面转换读取完整正文、Methods、Results、Discussion、References、COI 和 Figure 1–4 图注。 |
| [原始 PDF](https://www.medrxiv.org/content/medrxiv/early/2026/08/07/2026.08.04.26359742.full.pdf) | 经 Jina 取得 29 页 PDF 的文本，包含 Table 1 全部单元格；图像未作像素读数，未从散点图估计时间戳。 |
| [源 XML](https://www.medrxiv.org/content/medrxiv/early/2026/08/07/2026.08.04.26359742.source.xml) | 经转换读取文章正文，核对补充文档引用、方法与 Data Availability；未取得 Supplemental Document 1 文件链接。 |
| [补充材料入口](https://www.medrxiv.org/content/10.64898/2026.08.04.26359742v1.supplementary-material) | 经转换返回文章摘要和通用导航，未列 Supplemental Document 1 下载项；不能据此说该文档不存在或其中没有内容。正文称其涉及非正态性与年龄影响分析，当前时间差公式不依赖这项分析。 |
| [Data/Code](https://www.medrxiv.org/content/10.64898/2026.08.04.26359742v1.external-links) | 指向下述 GitHub；未发现其他补充表、Zenodo 或 OSF 下载项。 |
| [PoseEstimation_Frailty_GaitAnalysis](https://github.com/KalebEBurch/PoseEstimation_Frailty_GaitAnalysis) | GitHub 页面显示空仓库，`git clone --depth 1` 也返回 empty repository；没有可读取的数据、README、源代码或示例，不能声称复现作者整套管线。 |
| [PMC13484832](https://pmc.ncbi.nlm.nih.gov/articles/PMC13484832/) / Europe PMC | PMC 当前仅摘要，并明确全文转向预印本服务器；Europe PMC 页面请求失败。 |
| [OpenAlex DOI 记录](https://api.openalex.org/works/https://doi.org/10.64898/2026.08.04.26359742) | 提供 medRxiv PDF 与 PMC 位置；使用其指向的原始 PDF 获取全文，不用元数据代替正文。 |
| 浏览器途径 | web-access 依赖检查发现 Chrome，但 CDP proxy 连接超时；没有使用浏览器登录，也未创建浏览器标签。 |

Table 1 列名为 `Demographics / Description / Number / Percentage`，是人口学计数，不含计算参数。单独尝试 `/v1/T1` 得到通用页面，随后从 PDF 成功读取。Supplemental Document 1 未打开，无法记录其内部表名、列名或内容，明确保留此缺口。

正文引用 Stenum 等（2024）先前的 MATLAB 空间/视频分析流程；本技能不实现该流程、OpenPose 关键点检测或助行器反向拍摄的特例，也不冒充这项既有软件。作者本研究数据仓库为空不影响这里已公开定义的事件差，但禁止据此声称有视频自动识别实现。

## 印出示例与验证结论

全文 Methods、Results、Table 1、Figure 1–4 图注和 PDF 文本没有给出成对着地时间戳及其步时。Figure 2 是汇总一致性指标和散点，不提供可逐项核对的原始时间戳。Results 还印有步速及步速储备组均值，但它们不能验证本技能的事件时间差计算。因此没有可列入 `validation.examples` 的步时算例，也不从散点图拟合或反推任何输入。

`validation.status = draft`，`gap_zh` 以“预印本，未经同行评审”开头。`inputs_status = draft` 保留无印出算例的限制。先写 `tests/test_manifest.py` 再实现计算；测试中的事件数字是明确标注的合成软件夹具，仅用于单位、缺项、时间顺序、输出与旧文件清理检查，不是研究数据，也不算论文复现。

本技能是事件时间差，不是可按目标优化的风险模型或衰老时钟，不提供 `--targets` 或 `levers.json`。
