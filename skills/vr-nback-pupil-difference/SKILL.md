---
name: vr-nback-pupil-difference
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the 2-back minus 0-back difference from participant-standardized VR
  pupillometry condition means, with optional adjacent-load contrasts. Use for an existing VR n-back
  pupil report or a request to summarize standardized working-memory pupil responses. Requires
  processed condition means, not raw eye-tracker streams or ordinary eye photographs.
---

# VR工作记忆任务瞳孔反应差值

用户命令：

> 用我的VR n-back标准化瞳孔均值，计算2-back减0-back差值，并说明它能说明什么。

读取用户自己的CSV（`marker,value,unit`），执行：

```bash
python3 scripts/personal_report.py --measurements measurements.csv --out out
```

必需：`pupil_0back_z`、`pupil_2back_z`，单位`1`（无量纲z分数）。可选：
`pupil_fixation_z`、`pupil_1back_z`，提供后输出相邻负荷差值。
中文与英文别名见`skill.json`。`--age`、`--sex`为接口兼容的可选背景参数，
不参与计算，不能声称已作年龄或性别校正。

输入必须是同一次测量、同一套个人标准化尺度下的条件均值：测量人员先清理信号、
对个人时间序列统一z标准化、求每个区块均值，再平均同条件区块。
不能对每个条件单独z标准化，不能把毫米直径或百分比变化填成z分数。
只拿到原始眼动文件、截图或未经处理的毫米均值时，说明缺少上述标准化条件均值，
不要自行猜测取窗、双眼合并、插值边界或标准差约定。

输出`out/report.md`与`out/result.json`。缺输入、错单位或超软件范围时退出3，
输出`out/problems.json`和带论文卡片的失败报告，不填零或用群体均值代替。
缺少可选条件只省略对应差值。软件范围不是正常范围。

这不是可设置健康目标的风险模型，不提供`--targets`。
不要求用户提供论文、补充表、作者代码或患者队列数据；计算完全离线。

报告保留论文卡片、预印本状态、输入前提、局部复现与主读出未复现的区别，
以及以下原样边界句：

> 边界: 本报告只计算同一次VR任务中已标准化瞳孔均值的差值，不能诊断或排除认知障碍，不能估计痴呆风险、认知年龄或治疗收益，也不能据此开始、停用或调整药物。

证据、来源清单与操作限制见`references/claims.md`和`references/contract.md`。
