---
name: extreme-prs-threshold
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares an already computed, study-matched Alzheimer's polygenic risk score with the
  ancestry-specific extreme thresholds printed by Ward et al. (2026). Use when a person has the exact
  PRS configuration and reference standardization from Table 3 and asks whether their score reaches
  that study's extreme tail. Reports threshold membership and optional APOE context, not disease
  probability.
---

# 极端 PRS 阈值判读

本技能实现 Ward 等（2026）表3的四组切点，以图2包含等号的阈值表述作比较。
只读已计算的个人评分，不处理原始基因型，不执行补充材料中的 JRip 联合规则。

## 输入核对

1. 从本人的评分报告核对 GWAS、算法、超参数、遗传祖源和参考标准化来源。
   配置清单见 [产品合同](references/contract.md)，不可只按祖源选一个模型后给未知分数贴标签。
2. 只有确认是与该研究相同配置、相同参考标准化尺度的 PRS，才传入
   `--standardization study-matched`。商业 PRS、百分位、同样叫 z-score 的其他评分均不可替代。
   不清楚时要求补充本人的评分来源说明；不能自行估计或重建标准化常数。
3. 测量 CSV 使用 `marker,value,unit`，评分行名为 `prs_z`，单位为 `1`。
   `--ancestry` 只接受遗传推断的 AMR/AFR/EAS/EUR，不按国籍或自报族群推断。
4. 年龄必须提供；低于研究最低年龄时报告会标注外推限制。可选性别只作背景。
   `--apoe` 可选，接受 e22/e23/e24/e33/e34/e44；不补猜未知分型。

## 一条用户命令

以下是已经确认配置的东亚祖源输入示例；其他祖源使用合同列出的配置标识。

```bash
python3 scripts/personal_report.py --measurements /path/to/my-prs.csv --age 72 --ancestry EAS --score-config kunkle-2019-lassosum-s1-lambda0.00264 --standardization study-matched --apoe e33 --out out
```

报告为 `out/report.md`，机器结果为 `out/result.json`。
缺项、配置不符或单位/数值错误时退出3并写 `out/problems.json`，不生成个人计算结果。
每次运行会移除上一次遗留的结果或问题文件，避免失败后读取旧结果。

## 公共资料与输出约束

- 切点与模型配置已冻结在 `scripts/presets.py`；不得向用户索要论文、补充表、参考面板或 ADSP 队列。
- 仅输出达到/超过或低于印刷切点。APOE 只展示分型，不改变表3切点。
- 不将病例对照样本中的病例比例、零对照观察或研究 P 值作为个人风险。
- 未命中不能解释为安全或排除疾病。原研究将 MCI 和 AD 合并为病例。
- 不生成遗传评分的生活方式目标或 `levers.json`，不提供药物剂量或开始/停止用药指令。
- 预印本必须维持 `validation.status: draft`，保留已复现的两个讨论示例。

每份报告保留以下边界句：

> 边界：预印本，未经同行评审。本结果只比较同配置、同标准化尺度的 PRS 与研究切点，不是个人患病概率，也不能确诊或排除阿尔茨海默病；研究将 MCI 与 AD 合并为病例，阈值尚待独立前瞻验证，不能据此开始或停止用药。

来源差异、补充表歧义和适用范围详见 [证据核对](references/claims.md)。
