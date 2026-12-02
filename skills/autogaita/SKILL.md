---
name: autogaita
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Measures a person's single walking cycle from calibrated, manually segmented 2D
  hip, knee, ankle and midfoot coordinates using the AutoGaitA method. Reports measured stride length,
  hip oscillation, knee/ankle angles and a normalized cycle profile. Use for personal gait tracking
  data or comparing equivalent walking recordings; requires image tracking and calibration. Does not
  infer biological age, propulsion force or clinical risk. The printed-example check covers cycle
  resampling only.
---

# AutoGaitA 单周期步态测量

适用于用户已有自己的行走录像追踪坐标，想了解一次步周期的步幅、髋上下振幅、膝踝角度，或为两次同条件录像整理可比曲线。数据类型为影像追踪（imaging），不是体检化验或手环步数。

先确认输入是同一人、同一侧腿、直线地面行走的侧视二维坐标，已完成相机长度标定和追踪质量检查。第一帧为该腿本次离地，末帧为下次同侧离地，所有中间帧完整保留；末帧只作结束边界。x 沿前进方向增大，y 竖直向上且采用固定地面基线。原始像素、视频、三维坐标、跑台或转弯记录先交回追踪/测量流程，不猜测标定比例或周期边界。

## 一条命令

```bash
python3 skills/autogaita/scripts/personal_report.py --measurements my_gait.csv --out out
```

可选 `--age`（岁）和 `--sex female|male|other|unknown` 仅记录背景。`--bins` 默认为正文使用的 25；要与另一份记录比较时保持相同分箱数。只有复现正文演示时才用 10。此处没有可设目标的风险/年龄模型。

## 测量表

CSV 列名为 `frame,item,value,unit`。frame 是从 0 开始、连续递增的采样编号，每帧须有下列九个测量。通用测量三列见清单；frame 为额外必需的分组列。

| item | 含义 | 标准单位 | 接受的其他单位 |
|---|---|---|---|
| time_s | 该帧时间戳 | s | ms |
| hip_x_mm / hip_y_mm | 髋的水平/垂直坐标 | mm | cm、m |
| knee_x_mm / knee_y_mm | 膝的水平/垂直坐标 | mm | cm、m |
| ankle_x_mm / ankle_y_mm | 踝的水平/垂直坐标 | mm | cm、m |
| midfoot_x_mm / midfoot_y_mm | 足中点的水平/垂直坐标 | mm | cm、m |

别名、单位换算和合理宽范围由 `skill.json` 与 skillkit 管理。CSV 不得混用不同人的数据或两侧腿。缺测、重复、错误单位、非等间隔时间戳、关节点重合时退出 3，并在 `out/problems.json` 说明需要核对的帧和测量。不能用 0 补缺项。输入失败时清除旧的结果文件，报告保留论文卡片和边界。

## 输出与解读

读取 `out/report.md`、`out/result.json` 和 `out/normalized_cycle.csv`。报告先放论文卡片，随后列本次周期的实测步幅、到最大足端前进位置的时间、完整周期时长、前半段髋振幅、膝踝内角极值。归一化文件包含四点 x/y 和膝踝角度随周期百分比的曲线。末帧不参与极值；原始周期的极值不会用重采样曲线替代。

复现证据只涵盖正文印出的周期重采样算例；公开代码直角测试另作几何核对。这不等于复现真实人体病例的全部输出或通过临床验证。单周期不能代表一个人的稳定步态；坐标视角、追踪误差、走路速度及标注方式都影响结果。不要按年龄、性别、现用药修改数值或给出正常/异常分档。

禁止向用户索要论文、补充表、作者的 GitHub 数据或 MoVi 队列。算法来源已核查，个人计算可离线执行。用户只需自己的标定坐标和边界标注。

人体推进力相关回归的截距、时间系数未齐全，本技能不使用该模型；也不从 PCA 载荷反推年龄。完整约定见 [contract.md](references/contract.md)，证据范围见 [claims.md](references/claims.md)，材料逐项核查见 [sources.md](references/sources.md)。

每份报告必须原样保留：

> 边界：这是单个步周期的描述性运动学测量，不能据此判定衰老程度、肌力或推进力、跌倒风险，也不能用于开始、停用或调整药物。
