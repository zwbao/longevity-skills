---
name: mhas-frailty-trajectory-contrast
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes a conditional frailty-index contrast from baseline age, sex and health
  information using the MHAS longitudinal mixed-effects model. Use for questions about frailty
  trajectory differences relative to an explicitly chosen reference age and profile, or hypothetical
  baseline-profile changes over follow-up.
---

# 衰弱轨迹固定效应差值

用户命令：**“按墨西哥衰弱轨迹模型，用我的基线年龄和健康资料，算与指定年龄参照人的衰弱差值。”**

读取 `skill.json` 的输入定义，整理用户自己的 `marker,value,unit` CSV，然后运行：

```bash
python3 scripts/personal_report.py --measurements profile.csv --age 60 --sex female --out out
```

`--age` 必须是基线年龄，`--sex` 接受 male/female、男/女或论文编码 1/2。
测量表必须包含 `reference_age_years`、`time_years` 及以下全部基线类别。不要用零补缺项。
参照年龄由用户选择，不能把论文样本平均年龄当作默认输入；比较时点限基线后 0–17 年。
这是同一时点下的两组资料差异，不是此人随时间增加的 FI。

| CSV 键 | 填法 |
|---|---|
| reference_age_years | 参照基线年龄，50–105，单位 a |
| time_years | 基线后年数，0–17，单位 a |
| education | 1=高中以下，2=高中或职业教育，3=高等教育 |
| rural | 0=城市，1=农村 |
| vigorous_activity | 每周至少三次剧烈活动：0=否，1=是 |
| smoking | 0=从不，1=既往，2=当前 |
| self_rated_health | 1=极好，2=很好，3=好，4=一般，5=差 |
| drinking | 0=目前不饮酒，1=目前饮酒；见 contract.md 的标签差异 |
| insurance | 0=无政府医保，1=有 |
| cognition | 1=正常，2=认知正常伴工具性日常活动障碍，3=认知损害但无痴呆，4=痴呆 |

类别单位均为 `1`，只接受整数编码。认知状态用已有评估，不能根据一两句主诉猜测。
年单位接受 skillkit 的“岁”“年”“years”等等价写法；没有跨量纲换算，也不使用不确定的 LOINC。

参照组合为指定基线年龄的男性，财富与用户相同；其他类别均为表 S6 的基准组。
报告必须列明每项参照条件，并说明这是数学参照，不是推荐的健康状态。
财富在差值中抵消，不需要财富报告。不能用这份工具输出绝对 FI 或“未来会衰弱多少”。

如果用户提供目标情景，用同样表头的部分 CSV 加 `--targets targets.csv`。
支持八项基线类别的情景替换；不支持年龄、性别、参照年龄、时间目标。
`out/levers.json` 包含所有输入的当前敏感度（类别用各水平的有限差值）、逐项目标变化及合并结果。
不对类别差值求导，不排名或推荐目标。尤其不能按吸烟、饮酒的负系数推荐相关行为。

成功写 `report.md`、`result.json`、`levers.json`。缺项、错误单位、超范围或非法类别退出 3，写 `problems.json`，本次不输出计算结果。
报告用中文，以论文卡片开头，保留以下原句：

> 边界：预印本，未经同行评审；这是墨西哥队列中的条件关联差值，不是个人绝对衰弱指数、干预效果或寿命预测，不能据此开始或停止用药。

系数已冻结在 `scripts/presets.py`，来源为 Brunetti 等 medRxiv 2026 补充表 S6 多重插补列。
禁止向用户索要全文、补充表、MHAS 原始队列或 Stata 模型文件。
不计算表 S7 的死亡前轨迹，也不向活着的用户索要“离死亡还有几年”。
详见 [计算合同](references/contract.md) 和 [证据核查](references/claims.md)。
