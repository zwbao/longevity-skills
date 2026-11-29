---
name: regional-wmh-memory-contrast
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Converts two matched regional white matter hyperintensity volumes into a
  cohort-specific contrast in verbal-memory associations between the study's self-identified NHA and
  NHW groups. Use for research interpretation of frontal juxtacortical or parietal deep WMH
  measurements. Requires processed bilateral regional MRI volumes and an explicit reference. Does not
  predict an individual's memory score, dementia risk, or treatment response.
---

# 区域白质高信号与记忆关联差值

适用于持有两份可比的、已完成质量控制的区域 WMH 定量结果的用户。
输出是把个人体积对比代入研究斜率得到的关联差值，不是临床评分。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --model ehbs_frontal_layer4 --out out
```

输入 CSV 表头为 `marker,value,unit`，必需两行：

| marker | 含义 | 单位 |
|---|---|---|
| wmh_volume_ml | 当前双侧区域 WMH 体积 | mL 或 uL |
| reference_wmh_volume_ml | 同一区域的明确参照体积 | mL 或 uL |

`1 uL = 1 mm³`，`1 mL = 1 cm³ = 1000 mm³`。测量表只接受 mL/uL，
报告写 mm³ 时可以保持数值不变、改标 uL；不能把 mm³ 数值直接标为 mL。
不接受已经取对数的体积、颅内容积百分比、Fazekas 分级或全脑 WMH 体积。

模型必须按实际分区选定：

- `ehbs_frontal_layer4`：双侧额叶近皮质白质第4层，RAVLT 延迟回忆关联。
- `nacc_parietal_layer3`：双侧顶叶深部白质第3层，Craft Story 21 延迟回忆关联。

深度层按论文的四层 bullseye 分区定义，不是任意“深部”或“近皮质”标签。
两模型对应不同区域、队列、量表；不能相加、合并或择优。可分别运行到不同输出目录。
不能根据用户族群替换区域。无需收集用户的族群身份。

参照可以是同一人既往的同一区域体积，也可以是用户明确指定的比较值。
不要默认用零作参照；即使两次 MRI 是纵向测量，输出仍是横断面模型换算。
可选 `--age`、`--sex` 只校验上下文，不参与计算。

不要让用户下载论文、补充表、ANTs、研究队列或其他公开资源。
参数已随技能冻结；本技能不分割原始 MRI，也不会把普通影像文字描述猜成体积。
缺输入、错单位、超范围或模型不明确时退出 3，读取 `out/problems.json` 告知用户具体缺项。

报告 `out/report.md` 开头保留论文卡片；`out/result.json` 提供结构化输出。
结果解释、族群自我认同及外推限制、HABS-HD 的不一致结果、预印本状态必须保留。
不提供目标体积或用药建议；这是描述性影像关联对比，不是可设置干预目标的风险模型，故不提供 `--targets`。

边界句原样保留：

> 这是预印本中的人群横断面关联换算，不是个人记忆、认知下降或痴呆风险预测，不代表改变白质高信号体积的治疗效果；不能据此开始或停止用药。

参数、数学合同与取材记录见 [references/contract.md](references/contract.md)、
[references/claims.md](references/claims.md)、[references/sources.md](references/sources.md)。
