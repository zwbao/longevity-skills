---
name: activity-logratio-cognition
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the daily average natural log-ratio of accelerometry-derived MVPA to low-light
  activity and cognitive association differences between personal recording periods using two
  published adjustment models. Use when an older adult has activity minutes classified with the
  study's wrist accelerometry protocol and asks about activity composition, cognitive associations, or
  target scenarios.
---

# 活动时间对数比与认知关联

用自己的逐日有效记录计算 MVPA／低强度轻活动的平均对数比。来自 Callow 等 2026 年的横断面研究；只实现两个表中均有的这一项对比，不把不同对比的回归系数加在一起。

用户命令：

```bash
python3 scripts/personal_report.py --measurements current.csv --reference reference.csv --age 82 --out out
```

输入为 CSV/TSV 长表，基础列 `marker,value,unit`；多日必须加 `day` 列。同一天每项仅一行，`day` 是任意非空唯一日标记。没有 `day` 列只代表一个有效日，不能把多日均值当作一天。

| day | marker | value | unit |
| --- | --- | ---: | --- |
| d1 | mvpa_min | 60 | min |
| d1 | low_lipa_min | 90 | min |

上表只是输入格式示意，不是论文个体示例。单位可用 min、h 或 s，按 manifest 精确换算。两类活动必须各自至少一分钟（论文的分类时间分辨率）、合计不超过一天；缺项或单位错误退出 3，输出 `out/problems.json`。不能加伪计数、补零或悄悄删去零活动日。

先确认记录来源：非优势腕 ActiGraph Link GT9x 的 1 分钟三轴向量幅度活动计数；低强度轻活动采用 `scripts/presets.py` 中下限包含、上限不包含的区间，MVPA 从该文件的阈值起。入床时段已排除，日界限为中午至次日中午；部分日、缺失超过 10% 的日不纳入。用户需提供按此协议确认有效的逐日分类分钟，本技能不处理原始信号、缺失时间填补或入床时段判读。睡眠、MET、步数、普通手环的“运动分钟”或自报时间不能自动映射成这两项。

`--age` 必填，限论文年龄范围；仅用于适用性检查。`--sex` 可选，仅上下文，不进公式。输入只需这两类互斥活动，剩余时间不参与该对数比，不能声称其余活动保持不变。

`--reference` 可选，代表本人的另一个记录期，与当前期采用相同测量协议，可有不同天数。提供后计算当前减参照的关联差；缺少时只输出当前对数比，认知关联差为 null。不要把队列均值补作个人参照。年龄、性别等调整变量相同是差值解释的条件；缺少完整截距和协变量系数，不算绝对认知分数，也不校正跨期协变量变化。

`--targets` 可选，格式同测量表，按当前 `day` 覆盖填写的项，其余输入保持原值。目标只能指向已有日。每次写 `out/levers.json`，含每日每项敏感度；有目标时还含单项与全部目标情景。单项目标若超出日总时间，则该项为不可行、差值为 null。敏感度为数学偏导，不指定其余时间从何处转移，也不等同于等时替代模型。不要由模型反推运动处方或建议目标。

输出 `report.md`、`result.json` 和 `levers.json`。报告以论文卡片开头，四个认知领域分别呈现模型 1 和额外调整步速的模型 2，单位为认知标准化因子分数。论文没有印个人预测示例，验证仍是草稿。

不要要求用户寻找论文 PDF、补充表、ARIC 数据或代码。系数已冻结于 `scripts/presets.py`，来源和计算合同见 `references/`。

每份报告保留：

> 边界：这是老年人横断面研究中的活动时间比例关联，不是个人认知分数、痴呆风险或改变活动后的疗效预测；不能据此开始或停止药物，也不能把低强度轻活动的负关联理解为应减少活动。
