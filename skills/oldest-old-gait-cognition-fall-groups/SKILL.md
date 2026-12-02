---
name: oldest-old-gait-cognition-fall-groups
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example.
  根据标准四米步行计时、性别和既有专业认知诊断，确定九十岁以上人群的步速与认知研究分组，并查表显示对应人群的跌倒发生率比。适用于询问超高龄老人步速、认知与跌倒关联的场景；不诊断认知损害，不计算个人跌倒概率。
---

# 步速与认知的跌倒关联分组

按 Colcord 等，GeroScience 2026 的主分析执行。先确认输入来自同次或同期评估：实足年龄、研究性别分层、已完成的标准四米步行计时、既有专业认知诊断。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 93 --sex female --cognition normal --out out
```

测量文件使用 `marker,value,unit` 三列；一行为 `walk_4m_time_s,10,s`。这是格式示例，不是论文病例。也接受中文名“四米步行时间”和分钟 `min`（换算为秒）。输入为完成四米的时间，不能把步速数值填入时间栏。

采用论文的四米方案：以平时速度行走，计时段之前留加速空间、之后留减速空间；首只脚越过起点和终点时计时。测量布局和来源详见 [合同](references/contract.md)。只读取已完成的标准测量；不能完成时不填零、不勉强完成。其他距离、TUG、静止起步或穿戴设备平均步速不能替代。

`--cognition` 只接受 `normal`（无认知损害）、`cind`（认知损害但无痴呆）、`dementia`（痴呆）。后两者按论文合并为认知损害。由专业人员形成的诊断不能用“有点健忘”或单项量表分数替代；没有结论就说明缺项。

`--sex` 接受 `female` / `male`，不猜测。`--age` 仅检查主分析样本年龄范围，超范围停止，不做个人年龄校准。

可选 `--targets targets.csv` 使用相同表头，只接收用户指定的另一四米计时，保持性别和认知诊断不变。`levers.json` 展示切点两侧关联及指定情景，不能解释为训练获益或据此设置步速目标。

不向用户索取论文、补充表、队列原始数据或代码。全部所需分组规则与表2人口学调整列已冻结在 `scripts/presets.py`，运行无需联网。方法来源、表格列名、研究限制见 [核对记录](references/claims.md)。

输出 `out/report.md`、`out/result.json` 和 `out/levers.json`。报告从论文卡片开始，先说明个人分组，再明确列出的是人群关联。`none` 是参照组，不能叫“无跌倒风险”。错误输入返回退出码 3，写 `out/problems.json` 和无结果报告，不用默认值补齐。

每份报告保留原句：

> 边界: 本报告只按研究定义分组并列出对应人群的跌倒发生率比，不是个人跌倒概率，不是临床验证的高低风险判定，也不能预测加快步速后的获益；不能据此限制活动、决定助行器或开始、停止药物。
