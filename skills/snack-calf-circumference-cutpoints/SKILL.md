---
name: snack-calf-circumference-cutpoints
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Classifies an older adult's calf circumference using the sex-specific SNAC-K study
  cutpoints. Use when a person aged 60 or older asks whether their calf measurement falls below the
  study definition used as a proxy for low muscle mass. Accepts circumference, age and sex; reports a
  category, not a diagnosis or a prediction of future muscle decline.
---

# SNAC-K 小腿围分档

按 Celik 等发表于 GeroScience（2026）的操作定义，对照个人小腿围。
适用于有实测小腿围、年龄及论文性别分层信息的老年人。

## 输入与运行

用户只需提供自己的小腿围 CSV/TSV（`marker,value,unit` 三列）、年龄和性别。
小腿围键为 `calf_cm`，也接受“小腿围”“Calf circumference”“CC”等清单别名。
单位使用 cm，或明确标出 mm、m、in，由 skillkit 换算。不要输入大腿围或体脂秤肌肉量。

```bash
python3 skills/snack-calf-circumference-cutpoints/scripts/personal_report.py --measurements measurements.csv --age 70 --sex male --out out
```

`--age` 必填且至少 60 岁；`--sex` 必填，接受 male/男 或 female/女。
年龄用于适用范围检查，不改变切点。未知性别不能猜测或使用另一分层替代。
论文没有明确小腿围侧别、测量姿势、重复次数，不能把自定规则说成论文规程；记录实际方法。

## 输出与解释

读取 `out/report.md` 和 `out/result.json`，显示换算后的小腿围、性别切点及分档。
严格小于切点为 `below_cutpoint`，等于或高于为 `not_below_cutpoint`。
公式和常数仅在 `scripts/presets.py` 与脚本中维护。
输入缺失、单位错误、非法或超范围时退出 3，读取 `out/problems.json` 告诉用户需要补测或更正什么；不填补缺失值。

不要向用户要论文、SNAC-K 个体数据或补充材料。方法常数已经冻结，运行无需联网。
已阅读材料及列名见 `references/claims.md`；产品范围及验证缺口见 `references/contract.md`。
正文没有公开分析代码链接。此技能不计算房颤/炎症分组的个体轨迹，也不合并握力或椅子起立指标来诊断肌少症。

报告先放论文卡片，再给个人分档。说明瑞典社区队列的适用局限、小腿围受脂肪和水肿影响，以及未低于切点并不能排除问题。
这是分档规则，没有可用于目标优化的风险方程，不提供增大小腿围后的获益情景。
验证为草稿：阈值核对和软件边界测试不等于复现论文个人算例。

每份报告原样保留：

> 边界: 本结果仅按 SNAC-K 队列切点分档；小腿围是肌肉量的间接指标，不能诊断肌少症，不能预测个人房颤、失能或肌肉下降风险，不能据此开始或停用药物。
