---
name: global-proteomic-age
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Combines existing Tanaka, Lehallier, Sathyan, Oh conventional and Wang midlife SomaScan
  predicted ages into the published Global proteomic age using an equal mean. Use when a person
  already has all five clock ages from the same sample and asks to calculate Global age or compare
  hypothetical input ages.
---

# Global 蛋白组年龄

读取一个人同次采血已经算好的五项 SomaScan 时钟年龄，按 Robinson 等
（Nature Aging，2026）的 Global 定义取等权均值。先确认报告给的是预测年龄，
不是 age gap 或 z 分数；不从原始蛋白强度训练或重建五个基础时钟。

```bash
python3 scripts/personal_report.py --measurements my_clock_ages.csv --out out
```

输入表头为 `marker,value,unit`，每种时钟一行，必须全部提供：

| marker | 内容 |
|---|---|
| tanaka_age_years | Tanaka 预测年龄 |
| lehallier_age_years | Lehallier 预测年龄 |
| sathyan_age_years | Sathyan 预测年龄 |
| oh_conventional_age_years | Oh conventional 预测年龄，不能用 organismal 或器官模型代替 |
| wang_midlife_age_years | Wang midlife 预测年龄，不能用晚年版代替 |

单位用 `a`、`years`、`岁` 或 `mo`；`mo` 按精确的 1/12 换算为年。
中文名称和英文别名见 skill.json。不要把 Olink ProtAge、器官年龄、年龄差或
不同采样日期的读数拼在一起。不要替换缺项或只平均已有时钟。

`--age` 可提供采血时实足年龄，仅用于适用范围提示；`--sex` 可提供
male/男、female/女作为背景。这两个参数均不参与均值计算。
`--targets` 可指向同表头的部分或全部假设年龄，生成数学情景；这些读数不是
可直接改变的健康指标，不可据此设定治疗目标或估计行为干预收益。

成功输出中文 `out/report.md`、`out/result.json` 和 `out/levers.json`。
缺项、错单位、越界或读入失败时退出码为 3，写 `out/problems.json` 和含论文卡片的
错误报告，清除上次运行的结果。不要向用户索要队列数据、补充表、系数文件或代码仓库。
运行不联网，公开材料的核查记录见 references/materials.md。

报告必须说明验证仍为 draft。不能把 Global 年龄减实足年龄当作论文校正后的
Global age gap；不能套用论文的队列风险比估计个人风险或剩余寿命。

必须保留的边界句：

> 边界：本报告仅合成五项既有蛋白组预测年龄；不计算经队列校正的 Global age gap、年龄差 z 分数、个人疾病风险或寿命，也不能据此开始或停止用药。

公式范围和验证缺口见 references/contract.md；研究设计及材料之间的差异见
references/claims.md。
