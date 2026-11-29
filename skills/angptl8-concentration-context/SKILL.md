---
name: angptl8-concentration-context
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares a person's absolute circulating ANGPTL8 concentration with the approximate
  reference position described in a human aging-model analysis. Use when a person has an ANGPTL8
  laboratory result and asks how it relates to this study. Returns an exploratory concentration
  comparison in Chinese, not a biological age, mortality probability, diagnosis, or treatment goal.
---

# ANGPTL8 浓度的探索性研究对照

用户命令：**“用我的 ANGPTL8 检测结果，与这篇研究的约略参考位置比较。”**

先确认是 ANGPTL8 绝对浓度，保留检测报告的单位、平台和采样条件。
接受 CSV/TSV（`marker,value,unit`），不从 PDF 猜测数值；请用户确认后再录入。
不能把 ANGPTL3、ANGPTL4、ANGPTL3/8 复合物、Olink NPX、SomaScan RFU
或转录组表达量换算为 ANGPTL8 绝对浓度。

运行 `python3 scripts/personal_report.py --measurements measurements.csv --out out`。
可加 `--age`（岁）、`--sex male/female`，二者仅作上下文，不改变比较结果。
不要求年龄、性别齐全；绝对浓度缺失、单位错误或输入不合法时停止，
读取 `out/problems.json` 告诉用户需要补充或更正什么。

报告为 `out/report.md`，机器读出为 `out/result.json`。
先展示论文卡片，再展示浓度与约略位置的比较，保留 draft 状态和检测平台可比性限制。
该方法不是可设定干预目标的风险方程；不提供目标优化或降低浓度的获益估计。

论文为 He 等，Aging Cell，2026，DOI 10.1111/acel.70671。
`scripts/presets.py` 是参考位置的唯一计算定义。全文、所有补充材料、相关数据记录的
核查见 `references/claims.md`；模型未实现的原因见 `references/contract.md`。
不要向用户索取期刊附件、GEO 数据、作者训练数据或模型权重。

每份报告必须保留：

> 边界: 约 250 pg/mL 是人群模型偏依赖分析的探索性参考位置，非临床验证阈值；本报告不能诊断脂肪衰老、计算个人生物年龄或死亡概率，也不能据此开始、停止或调整药物。
