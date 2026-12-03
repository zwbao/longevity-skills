# 产品合同与可行性核查

1. 用户提供年龄、论文性别分层，以及已有非增强腹部 CT 的 L3 单轴位全腹肌群、5 mm 层厚确认和 SMD（HU）或 NAMA/TAMA（百分数）至少一项。
2. 技能已从出版社全文和唯一补充文档 ESM 1 取得四条预警线，冻结在 `scripts/presets.py`，不在运行时下载，不要求用户提供研究文件或队列。
3. 报告只显示个人测量与同性别预警线的相对位置，不估计 CFS、失能、认知损害或跌倒概率，不作诊断、联合评分或用药建议。

本次由 LONGPI_PIPELINE=1 明确授权实现，按用户的流水线要求直接执行，无需追加合同确认。

## 原始材料与定位

核查日期：2026-12-04。用户注明本机无浙江大学缓存，直接打开出版社公开版本。下载的全文、PDF、DOCX 和图像留在 `/tmp/ct-muscle-paper/`，不复制进仓库。

- [出版社文章页](https://link.springer.com/article/10.1007/s11357-026-02279-8)：全文 HTML，在线 2026-06-16；阅读 Methods、Results、Discussion、Data availability 和利益冲突声明。
- [正文 PDF](https://link.springer.com/content/pdf/10.1007/s11357-026-02279-8.pdf)：阅读全文、表 1–2、图 1–3；表 1 的人口/肌肉指标列为 Overall、Female、Male、p-value；表 2 按 ADL、QoL、CFS≥6、认知、抑郁、跌倒列出 Beta/OR、95% CI、P-value、R²/auROC 及未调整/多变量行。没有完整风险模型截距和各调整变量的全套系数，不实现概率模型。
- [唯一补充文件 ESM 1](https://static-content.springer.com/esm/art%3A10.1007%2Fs11357-026-02279-8/MediaObjects/11357_2026_2279_MOESM1_ESM.docx)：下载并展开全部文档文字、表格和四张内嵌 PNG。补表 1 的列为 Variable 1、Variable 2、Correlation coefficient、P-value、Adjusted p-value；补图 S1 A/B 为 SMD 与 NAMA/TAMA 性别分布；补图 S2 为女性、男性两幅相关矩阵。没有遗漏未下载的补件或外链代码/数据。
- 正文 Data availability：个体数据向通讯作者申请，没有公开下载地址；文章没有链接 GitHub、Zenodo、OSF 或其他计算仓库，故无可克隆代码。文献中的他人方法不当作本文发布的实现。

## 完整参数清单

| 指标 | 女性 | 男性 | 定位 |
|---|---:|---:|---|
| SMD，HU | 17.22 | 23.18 | 补图 S1A 红色 Alert 标注 |
| NAMA/TAMA，% | 26.53 | 36.53 | 补图 S1B 红色 Alert 标注 |

S1 图注说明这些线来自 CFS≥6 者按性别分层的均值。按数字标注读取，未从坐标或散点反推精度；未重新拟合阈值。

Methods / Lumbar skeletal muscles measured by CT scan：SMD 是 SMA 内平均衰减值；SMA=NAMA+LAMA。NAMA 为 +30 至 +150 HU、LAMA 为 −29 至 +29 HU、IMAT 为 −190 至 −30 HU。NAMA/TAMA 指数为面积之比乘 100；不是 NAMA/SMA。TAMA 包括肌内/肌间脂肪，图 3 的三个成分百分数也与这个分母相符。

比较使用每项未作显示舍入的输入；严格低于、高于、等于分别输出 `below_line`、`above_line`、`on_line`。论文未明确等号归属，故不擅自实现 ≤ 的二分类，也不把两项合为综合阳性。两项只提供一项即可，未提供项的个人值和位置为 null，但仍显示同性别参照线。

## 输入检查与工程范围

SMD 接受 HU，范围 −29 至 150 来自其 SMA 像素组成边界；不得以 mg/cm³ 或其他密度单位转换。NAMA/TAMA 的范围为 0–100%，明确接受比例单位 1，以精确因子 100 转换；别名输入必须写单位。年龄至少 65 岁；120 为软件合理性上限，不声称论文最大年龄是 120。CT 层厚的输入范围 0.1–20 mm 仅检查录入，计算条件为恰好 5 mm；cm→mm 因子为 10。确认项用 score 中的 1 表示已确认，0 或其他值不能通过适用性检查。扫描条件只用于拒绝不适用输入，不改变研究阈值。

HU 尚未存在于本仓库单位表，因此在 `schema/units.json` 增加规范键 `hu`，独立维度 `ct_attenuation`、因子 1。该单位定义是本技能通过 lsk 校验的必要依赖；交付时必须与技能及 registry 变更一起保留，不能仅选取技能目录后遗漏。没有更改其他技能或共享校验逻辑。

不实现 `--targets` / levers：测量相对于均值的位置不是干预效应模型，跨线也不代表改善的因果收益。

## 验证状态

先写 `tests/test_manifest.py`，再写实现。`test_supplemental_figure_s1_printed_alerts` 逐项核对图中印出的四个数字，仅属来源常数检查。

正文图 3 A 给出 F、75y、NAMA 62.35%、LAMA 27.99%、IMAT 9.67%，图注 CFS=4；B 为 F、77y、NAMA 6.39%、LAMA 59.06%、IMAT 34.55%，图注 CFS=7。两幅图给的是临床个案标签，未打印以 S1 为规则的个人预警输出；也未打印 SMD。测试使用其中的年龄及 NAMA 百分数检查读入和输出，并未把临床 CFS 当成算法预测。不能拿三个已经舍入的百分数强行重建额外精度，更不能把人群均值之比当作个人值。

全文表格、全部补图、图注及数据声明均未给出可复现的个人预警算例；没有个体数据可重新计算 CFS≥6 组的均值。因此 `validation.status=draft`、`inputs_status=draft`。其余测试覆盖两侧和等号、男女选择、比例单位转换、无效单位/范围、扫描条件、缺项及重复运行旧结果清理，属于软件行为验证，不宣称论文算例复现。
