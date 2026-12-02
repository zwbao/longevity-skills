---
name: aud-cognitive-aging-lookup
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Looks up printed population estimates of AUD-associated equivalent cognitive aging
  years from current age and a confirmed lifetime alcohol use disorder history. Use for questions
  about lifetime AUD and cognitive aging. Preserves the preprint warning and confidence intervals;
  shows adjacent printed ages without interpolation when the person's age is between table nodes.
---

# 终生 AUD 史与认知老化等效年数查表

用户命令：

> 用我的年龄和已确认的终生酒精使用障碍史，查这篇研究的人群认知老化等效年数。

读取用户已有的病史记录和年龄，生成 `item,value,unit` CSV。例如已确认存在终生AUD史时写 `lifetime_aud,1,1`；已确认无该病史时写0。未知不能填0。不要根据目前喝不喝酒、AUDIT-C分数或本工具自行确诊。

执行 `scripts/personal_report.py --measurements <病史.csv> --age <年龄（岁）> --out <输出目录>`。`--sex` 可选，仅兼容上下文，不参与查表。标准库运行，无需联网。结果是 `report.md` 与 `result.json`；输入不合格时退出3并写 `problems.json`，各结果为null。

只接受表3覆盖的45–75岁。命中45、50、55、60、65、70、75岁时输出原表一行；其间年龄显示相邻两个原表节点，不插值，不把两行当作用户的估计区间。无终生AUD史时不输出暴露组年数，也不将其写为零。

数据已经冻结在 `scripts/presets.py`。禁止向用户索要论文PDF、补表、COGA原始数据、研究代码或NIH Toolbox测试分数。完整材料核查和方法范围见 `references/contract.md` 与 `references/claims.md`。

年龄与已发生的终生病史不是可修改目标。本方法不接受 `--targets`，不输出治疗、戒酒或改变当前饮酒量的获益模拟。

报告必须以论文卡片开头，保留“预印本，未经同行评审”，说明表值来自人群模型而非个人测量。不得把年龄间的认知差异写成用户的纵向下降速度，不给药物剂量或启停建议。

每份报告保留以下原句：

边界: 本结果只是预印本人群模型的查表参考，不是个人脑龄、认知下降速度、痴呆诊断或风险预测，也不能推算减少饮酒后的恢复年数；不能据此开始或停止药物。
