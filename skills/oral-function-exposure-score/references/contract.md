# 产品合同与可行性

1. 用户提供自己的三项口腔问题回答，按正文定义编码为0/1暴露值；可另提供年龄和性别作适用性上下文。
2. 技能维护者已读取 medRxiv v1 全文、唯一 Appendix 附件与 Data/Code 页，将所需二分规则和分档冻结在 `scripts/presets.py` 及输入说明中；运行不联网，也不让用户找问卷微观数据或调查权重。
3. 报告只输出三项得分、ECS总分和研究暴露分档，不输出个体结局概率、VCS、衰弱诊断、寿命或干预效应。

流水线已授权上述范围，未额外增加审批步骤。方法名为 Exposure Composite Score (ECS)，目录以口腔功能暴露评分命名。

## 写代码前的材料核查

DOI：10.64898/2026.07.20.26358509。版本：2026年7月22日发布的 medRxiv v1，未经同行评审。

- [文章页](https://www.medrxiv.org/content/10.64898/2026.07.20.26358509v1)：身份、作者、利益冲突及数据可用性声明。
- [全文](https://www.medrxiv.org/content/10.64898/2026.07.20.26358509v1.full)和[PDF](https://www.medrxiv.org/content/10.64898/2026.07.20.26358509v1.full.pdf)：已读 Methods、Results、Discussion 及 Tables 1–4。
- [Supplementary material](https://www.medrxiv.org/content/10.64898/2026.07.20.26358509v1.supplementary-material)：只列一份 Appendix，文件显示名 `supplements/358509_file02.docx`。
- [Appendix 原文件](https://www.medrxiv.org/content/medrxiv/early/2026/07/22/2026.07.20.26358509/DC1/embed/media-1.docx?download=true)：已读14页转换文本的 Tables A1–A13 和 Figures A1–A12 图注。
- [Data/Code](https://www.medrxiv.org/content/10.64898/2026.07.20.26358509v1.external-links)：仅声明数据可向作者合理申请，未列 GitHub、Zenodo、OSF 或其他代码/数据附件。

机器未提供浙大缓存目录。原站直接请求遇 Cloudflare 验证，浏览器 CDP 连接超时；以上页面、PDF和DOCX通过 web-access 允许的 Jina 转换取得并阅读。DOCX二进制直下未成功，但其14页转换正文和表格已读到；不声称下载了可打开的原始DOCX。图像本身未用于取值，评分分档全部取自可读图注及Table A3注释。下载的中间文件仅在临时目录，不复制入仓库。

## 参数逐项溯源

| 计算项 | 印出位置 | 实现 |
| --- | --- | --- |
| Exposure A：过去12个月因口腔问题进食不适；Often/Sometimes 暴露，Rarely/Never 未暴露 | Methods → Measures and Variables，OH3_04 | 输入 `eating_discomfort_exposed_binary`，只接收已二分0/1 |
| Exposure B：过去12个月因口腔问题回避食物；同A规则 | 同段，OH3_05 | 输入 `food_avoidance_exposed_binary` |
| Exposure C：自评口腔健康 Poor/Fair 暴露，其余有效回答未暴露 | 同段，OH3_01 | 输入 `poor_fair_oral_health_binary`；未知、拒答不属于有效未暴露 |
| Exposed = 1，Unexposed = 0；将三项相加 | Appendix Table A3末尾注释；正文ECS定义 | 三项等权相加，无模型拟合或额外截距 |
| 0 / 1 / 2 / 3 → No / Low / Medium / High Exposure | Figures A8、A9、A10图注及Table A3得分行 | `CATEGORIES`完整一一映射 |
| 65岁及以上社区居住者 | Methods抽样人群说明 | 年龄低于65岁提示外推限制；不改分数 |

没有缺失的ECS计算常数。输入的0/1是论文暴露定义本身，不猜测CHSS原始选项数字编码。输入单位为无量纲 `1`，没有其他需换算的单位，因此 `accept` 为空；没有确定的LOINC，不填写。可选年龄18–120是软件防错范围，不宣称论文有120岁的入组上限；schema的人群字段要求有限年龄上界，故不虚构 `population.age_years`，在正文及卡片明确65岁以上人群。

## 复现合同

先写 `tests/test_manifest.py`，再写计算脚本。Table A3直接印出逐项分数：

> Exposure Composite score is the sum of all Exposures wherein ‘Exposed’ is 1 and ‘Unexposed’ is 0.

`test_appendix_per_term_scores` 对每个输出核对0和1。Table A3三项暴露行显示 No Exposure 组均未暴露、High Exposure 组均暴露；Figure A8将两组分别对应0和3，`test_appendix_extreme_totals`据此核对总分。

Figure A8图注直接印出四档：

> The Exposure Composite Score has been grouped into No Exposure (score = 0), Low Exposure (score = 1), Medium Exposure (score = 2), and High Exposure (score = 3).

`test_figure_a8_categories` 核对每个整数分档，完全一致，不需容差。原文引文和示例保存在 `validation.examples`。没有反推、拟合或引入其他论文的常数。

读取正文与全部附录后未发现带完整个人回答及预测结果的个案示例；测试复现的是印出的逐项计分与分档，不能说复现了个人事件概率。预印本一律 `validation.status = draft`，`gap_zh`以“预印本，未经同行评审”开头；`inputs_status = verified`仅表示这些计分与输入接口通过核对。

Tables 3–4及A5–A13提供群体关联OR、CI、p值等，但没有个体绝对概率所需的完整截距/有序模型阈值与独立校准，不能直接当作预测器。Table A4是调查加权患病/结局比例，不是已验证的个人概率，本技能不将其作为个人输出。VCS的层数在正文和表格中另有不一致，完全不实现VCS。

该方法是描述性暴露计数，没有可用于推断“改善一项会减少多少结局风险”的目标模型，故不提供 `--targets`。所有失败路径退出3，写 `problems.json` 和包含论文卡片及边界的中文报告，并清除上次残留的结果。
