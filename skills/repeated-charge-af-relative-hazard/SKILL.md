---
name: repeated-charge-af-relative-hazard
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares a person's repeated CHARGE-AF percentage scores with an explicitly supplied
  reference trajectory using published Cox hazard ratios. Use for questions about repeated CHARGE-AF
  assessments, latest versus historical scores, or relative atrial fibrillation hazards. Supports full
  follow-up, five-year follow-up, and primary sex-stratified models.
---

# 历次 CHARGE-AF 评分的房颤相对危险度

接收已经算好的 CHARGE-AF 五年风险评分（百分数），不从原始体检项目重新算分。
先确认用户有明确的参照轨迹，且最新访视时尚未患房颤。参照由用户指定，不能自动用零、队列均值或“健康人”代替。

```bash
python3 scripts/personal_report.py --measurements scores.csv --model 4 --analysis primary --sex pooled --out out
```

CSV 表头 `marker,value,unit`。模型 4 需要 `visit4_pct`、`visit3_pct`、`visit2_pct`、`visit1_pct` 及各自的 `reference_` 前缀参照值。
`%` 单位中 2 表示 2%；比例值 0.02 必须标单位 `1`，按精确因子 100 换算。不能用 CHA₂DS₂-VASc 得分代替。

模型 1（默认）仅用访视 4；模型 2 加访视 3；模型 3 再加访视 2；模型 4 使用全部四次。不要因历史缺失而自动降级模型或填零。
访视 4 是最新评分，其他三次约在此前三年、六年、九年；任意间隔的重复测量不等同于论文设计。

`--analysis primary` 使用完整随访；`secondary` 为限制五年随访。`--sex pooled` 为总体模型；`male` 或 `female` 为表 4 主分析分层。五年分析没有性别分层系数，不能拼接两张表。
`--age` 可选，仅作为最近访视的上下文，不改变系数。研究招募时 45–64 岁，最新访视约九年后；不得声称在中国人群已验证。

可选 `--targets targets.csv`，只接受 `visit4_pct`。这是保持历史与参照固定的假设情景，不允许改变历史评分或参照来制造“改善”。输出 `levers.json` 含模型局部敏感度、目标结果和单项目变化；评分本身并非可直接干预的生物指标。

输出中文 `report.md`、`result.json`、`levers.json`。缺项、错单位、范围错误、无效目标等退出 3，并写 `problems.json`，不留下上次成功的数值结果。解释缺少哪次个人或参照评分，不猜测。

不向用户索要论文、补充表、ARIC 个体数据或代码；系数已按表 2 和表 4 固定在 `scripts/presets.py`。方法与材料核查见 `references/contract.md` 和 `references/claims.md`。

报告必须以论文卡片开始，并原样保留：

> 边界：预印本，未经同行评审；这是美国 ARIC 人群观察关联的模型换算，不是个人绝对发病概率、诊断或改变评分后的治疗收益；不适用于已确诊房颤者，不用于决定筛查频率，不能据此开始、停用或调整药物。
