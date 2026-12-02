---
name: psen1-ptau217-tertiles
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares an assay-matched plasma pTau217 concentration with the printed cohort tertiles
  for cognitively unimpaired Colombian PSEN1 E280A kindred carriers. Use for an existing
  second-generation Roche Elecsys research assay result when the person asks which study interval it
  falls in. Produces a Chinese report with a paper card and a categorical result.
---

# PSEN1 E280A 家系血浆 pTau217 三分位比较

适用于已经知道自己携带 PSEN1 E280A、属于论文哥伦比亚家系、采样时
30–60 岁且经专业评估认知未受损的人。检测必须是论文的 Roche Elecsys
第二代研究用血浆 pTau217 方法，不能由品牌名或项目名猜测平台一致。

用户命令：

> 用我的血浆 pTau217 检测结果，比较哥伦比亚 PSEN1 E280A 家系研究中的三分位区间。

## 需要的个人资料

读取 `skill.json` 中的输入定义，用 `item,value,unit` CSV 记录原始血浆浓度及
四项适用性信息。四项使用 1=已确认、0=否；未知留空，不能为让计算通过而填 1：

- `ptau217_pg_ml`：原始浓度，必须明确单位；接受 pg/mL、ng/L、ng/mL。
- `psen1_e280a_carrier`：已有明确的 PSEN1 E280A 携带结果。
- `cognitively_unimpaired`：采样时专业评估未达到 MCI 或痴呆标准。
- `colombian_kindred_member`：论文所研究的哥伦比亚 E280A 家系成员。
- `roche_second_generation_assay`：实验室确认与论文第二代研究用血浆检测一致。

年龄由 `--age` 传入，以采样时年龄为准。没有性别系数，不需要性别输入。
仅有 CDR、MMSE、自我感觉或 pTau217 结果不能替代认知状态或基因确认。
不得以低 pTau217 排除携带状态，也不通过此技能披露未知基因状态。

执行 `scripts/personal_report.py`，参数为 `--measurements`、`--age`、`--out`。
程序使用 skillkit 检查输入，输出 `report.md` 与 `result.json`；错误退出 3，
并写 `problems.json`。失败结果的分层字段为 null，不能引用旧结果。

## 解释结果

三分位规则全部来自 `scripts/presets.py`，中间区间包含两个端点。
个人输出仅为 lower、middle 或 upper。三分位界值不是诊断阈值；
报告里的最高组五年进展率仅是合并治疗组和安慰剂组的研究背景。
低、中组没有输出精确概率，不能从图形估读或借用另一分组的比例。

不提供 `--targets`：此方法只是研究区间比较，没有可用于设目标的个人风险方程，
跨区间不等于改变风险。不计算发病年龄、治疗效应或药物剂量。

切点和背景资料已冻结在技能中；不得要求用户提供论文、补充表、原始队列、
影像或研究代码。材料核对见 `references/claims.md`，限制见 `references/contract.md`。

报告以论文卡片开头，保留验证为 draft 的说明，并原样保留：

> 边界: 本报告只比较论文队列的三分位区间，不作诊断；队列进展率不是你的个人发病概率。不能外推到其他突变、普通人群、已认知受损者或其他检测方法，也不能据此开始或停止用药。
