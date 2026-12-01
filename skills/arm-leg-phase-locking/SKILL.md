---
name: arm-leg-phase-locking
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes a walking-bout arm–leg phase locking value from synchronized, processed
  arm-swing and contralateral foot-pitch angle traces using the Hilbert-phase method. Use for an
  individual's exported kinematic recordings; requires a continuous straight-walking bout. Does not
  process raw IMUs, smartwatch summaries, or diagnose frailty or Parkinson's disease.
---

# 臂腿协调相位锁定值

适用于个人已经取得的运动学时序。方法来自 Tan 等，medRxiv，2026，DOI 10.64898/2026.08.03.26359452，正文 5.2.4。预印本，未经同行评审。

## 运行

```bash
python3 scripts/personal_report.py --measurements my_bout.csv --protocol processed-contralateral-straight-bout --out out
```

需要安装 `scripts/requirements.txt` 的科学计算依赖。可选 `--age`（成年人的岁数）和 `--sex male|female|男|女` 仅作背景，不进入公式。不接受 targets；本方法不是风险方程或治疗目标模型。

## 输入先核实

CSV 为宽表，表头恰为 `time_s,arm_swing_rad,foot_pitch_rad`，每行一个采样点：

- `time_s`：从 0 开始的相对秒数，等间隔 100 或 200 Hz。
- `arm_swing_rad`：已投影到行进矢状面的有符号摆臂角，弧度；不是普通腕部 pitch。
- `foot_pitch_rad`：同一时点对侧足俯仰角，弧度；左臂配右足或右臂配左足。

两条角度均应在 [-π, π]，不以度数代填。清单用 SI 无量纲单位 `1` 表示弧度，`_rad` 后缀明确数值约定。
每次只提供一对臂腿、一个连续直线步行片段。必须先核实姿态重建、设备同步、对侧配对、非行走和转弯排除均已完成，才能设置 protocol。
不能仅凭文件名或表头假定这些事实。不要拼接多个片段、补齐丢点或把低质量片段删点后继续计算。

只有原始加速度、陀螺仪、腕表步数、步速、均值或已计算的 PLV 时，说明缺少逐点角度记录；不要伪造角度轨迹。
不用向用户索要作者研究数据、附录、GitHub代码或论文PDF。

## 输出与解释

读取 `out/report.md` 和 `out/result.json`。数值只属于输入片段及该臂腿组合。
1 表示相位差一致，0 表示相位差分散的数学端点；不把它们变成临床切点，也不把较高 PLV 自动解释为更健康。
不计算年龄百分位、摆臂幅度/不对称、衰弱等级、帕金森病诊断、跌倒概率或转弯恢复率。
不要将队列一致性误差、最小可检测变化或组间均值写成个人结果。

输入不完整或不合规时退出码为 3，读取 `out/problems.json`，告诉用户具体缺什么；本次结果值为空。
所有报告先放论文卡片，并保留下面的原句：

边界: 预印本，未经同行评审；本结果仅描述所给步行片段的臂腿相位一致性，不能诊断衰弱、帕金森病或预测跌倒，也不能据此开始、停止或调整药物。

## 来源与限制

输入协议、公式、Hilbert 边界处理、数值容差和复现缺口见 [产品合同](references/contract.md)。
样本组、全部表格列名和公开代码审计见 [来源核查](references/claims.md)。
原文说明充分的下游 PLV 公式可计算；本技能没有实现完整原始 IMU 算法。
附录已读到，代码仓库为空且研究原始数据未公开；未找到个人轨迹到数值 PLV 的完整印出示例，validation 保持 draft。
