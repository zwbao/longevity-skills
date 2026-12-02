---
name: oral-function-exposure-score
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the three-item Exposure Composite Score (ECS) for mouth-related functional
  problems from eating discomfort, food avoidance due to mouth problems, and perceived oral health.
  Use when a person asks to count these oral problems or reproduce the CHSS oral-function exposure
  score; returns component points, total, and exposure category, with Chinese explanations of the
  preprint's limits.
---

# 口腔功能问题暴露累加分

按 Menon 等 medRxiv 2026 预印本计算 ECS。只数三项暴露，不把人群关联变成个人结局概率。

## 一条命令

```bash
python3 skills/oral-function-exposure-score/scripts/personal_report.py --measurements answers.csv --age 70 --sex female --out out
```

`--age`、`--sex` 可省略，不参与得分。年龄用于提示未满65岁；研究对象是加拿大社区居住的65岁及以上成年人，机构居住者等不在抽样范围内。报告对其他人群的适用性没有验证。

## 准备本人的回答

`answers.csv` 表头为 `marker,value,unit`。三项均必填，`unit` 为无量纲 `1`，`value` 只允许整数 `0` 或 `1`。先向本人确认原回答，再按下表编码。不能从症状名称猜频度，也不能将不确定、拒答或缺项视为0。

| marker | 原回答如何编码 |
| --- | --- |
| eating_discomfort_exposed_binary | 过去12个月因口腔问题进食不适：经常 Often、有时 Sometimes→1；很少 Rarely、从不 Never→0 |
| food_avoidance_exposed_binary | 过去12个月因口腔问题回避食物：经常 Often、有时 Sometimes→1；很少 Rarely、从不 Never→0 |
| poor_fair_oral_health_binary | 自评口腔健康：差 Poor、一般 Fair→1；好 Good、很好 Very Good、极好 Excellent→0 |

前两项必须是由口腔问题引起，不把主动节食、食物偏好或过敏造成的回避算进去。第三项不是全身健康或心理健康。输入是已按正文二分的暴露值，不是 CHSS 的原始数字选项码；故不以裸 `OH3_04`、`OH3_05`、`OH3_01` 作为可接受的别名。完整别名见 `skill.json`。

用户只需提供自己的回答，不要索要 CHSS 微观数据、调查权重、论文 PDF 或附录。运行完全离线。缺项、错单位、非整数、越界或无法读取的文件，退出码为3，并生成 `out/problems.json` 和含论文卡片的中文说明，不输出分数。

## 输出和解释

读取 `out/report.md` 与 `out/result.json`。报告先给论文卡片，再给三项得分、总分与研究暴露分档；无暴露、低暴露、中暴露、高暴露只是研究命名，不是疾病严重程度或临床风险等级。“很少”发生仍计未暴露，因此0分不等于没有口腔疾病。

不计算 VCS、个人孤独或跌倒概率、生物年龄、寿命、改善后的风险下降，也不输出用药剂量。此方法是描述性症状计数，不是可据以设置健康目标的风险方程，因此不提供 `--targets` 或 `levers.json`。

每份报告必须保留：

> 边界: 预印本，未经同行评审；本报告仅按研究定义计数三项口腔问题暴露，不是衰弱诊断，不预测个人孤独、跌倒或照护概率，不推断因果或改善口腔状况的干预效果，不能据此开始或停止药物。

## 核查资料

- [产品合同与参数来源](references/contract.md)：核对实现范围、可复现部分及未实现输出时读取。
- [证据与材料核查](references/claims.md)：核对研究对象、来源清单、表头与原文矛盾时读取。

`validation` 保留附录 Table A3 和 Figure A8 的复现记录，但预印本状态始终为 `draft`；这不表示已验证个人预测能力。
