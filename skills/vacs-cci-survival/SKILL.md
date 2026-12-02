---
name: vacs-cci-survival
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. 将已有的 VACS-CCI 总分按公开多项式换算为十年生存率近似，并比较用户提供的假设总分情境。用于询问 VACS-CCI
  评分意义、长期生存概率或同一评分方法下的情境变化；不从化验重新生成总分，不输出个人生理年龄或预期寿命。
---

# VACS-CCI 十年生存率换算

用户命令：把我已有的 VACS-CCI 总分换算成十年生存率，并说明适用范围。

输入是已经获得的 **VACS-CCI 总分**。只有化验单或普通 Charlson 指数、VACS 1.0/2.0 分数时，不能替代；先说明缺少哪一种综合评分。不要要求用户寻找论文、补充材料、VA 数据或作者代码。

CSV/TSV 列为 `marker,value,unit`，例如：

```csv
marker,value,unit
VACS-CCI,36.1,score
```

执行：

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 65 --sex male --out out
```

`--age`、`--sex` 可选，仅核对研究范围和记录背景；不重复计入已有总分。研究年龄为30–90岁，年龄未提供时报告明确提示尚未核对。

用 `--targets targets.csv` 比较用户提供的假设总分，列格式相同。目标表只允许 VACS-CCI 总分；不得把年龄、性别或诊断状态作为可改变目标。总分情境不说明如何降分，更不证明降分可以延寿。始终输出 `out/levers.json`，包含总分敏感度；有目标时加情境结果与差值。

本实现只接受 **10.3–54.8 分**：这是表2和附录3所列中位分数的覆盖范围，是防止外推的实现限制，不是临床阈值。原评分理论范围0–100，范围外的分数可能有效，但这里不提供多项式估计。不会把超出0–100%的结果截断后伪装成概率。

成功写出 `out/report.md`、`out/result.json`、`out/levers.json`。缺少总分、错误单位、未知项目、超范围或格式错误时退出3，写出 `out/problems.json`，不留下旧结果。计分单位为 `score`，没有其他量纲换算；不把百分比作为评分单位。

每份报告从论文卡片开始，以中文说明验证仍为草稿：原系数在12组测试中的3组未复现表格值，详见 `references/contract.md`。不得擅自修正系数，或把队列中位年龄差写成此人的“生理年龄”。

每份报告保留原句：

> 边界: 这是美国退伍军人就诊队列的观察性模型近似，不是个人寿命或确定结局；未在中国普通人群完成外部验证，不能据此开始或停止药物、筛查或治疗。

不提供剂量、开药停药或筛查取舍建议。
