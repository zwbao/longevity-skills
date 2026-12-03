---
name: swfc-questionnaire
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates item points and a raw total from 29 personal responses to the Subjective
  Word-Finding Complaints questionnaire, fixed to the English item order in Table 2 of the 2026
  medRxiv version. Use for SWFC questionnaire scoring or documenting difficulty finding words or names
  in older adults. Produces a Chinese report without diagnostic thresholds, factor scores or disease
  probabilities.
---

# 主观寻词困难问卷

采用 El-Khaldi 等（medRxiv，2026，v1）的29项问卷，输入类型为个人自报问卷。它是描述性评分，适用于整理已经完成的原版回答。预印本，未经同行评审；不能把后续期刊版本的题序或五因子结构混入。

```bash
python3 scripts/personal_report.py --measurements my_swfc.csv --out out
```

CSV表头为 `marker,value,unit`。必须提供 `item_01_response` 到 `item_29_response` 共29项，单位均为 `1`，填0–5整数：0从不、1很少、2有时、3经常、4非常频繁、5总是。可选 `--age` 与 `--sex` 仅用于背景，不改变得分；不必为了计分补问。各题对应关系见 [items.md](references/items.md)。英文原题在[全文Table 2](https://www.medrxiv.org/content/medrxiv/early/2026/09/14/2026.09.11.26362870.full.pdf)的第25–28页，六档选项见Methods 2.2.1。

先核对作答版本及参照时间：本人比较当前与10年前的情况。第27项必须是英文Table 2中的“感到被他人冷落”，法文Supplementary Table 1的第26、27项文字重复，不能复制答案或默默改题。若用户只有该法文版本，不自动换算为英文版本；先核实本人实际回答的题意。中文索引仅供理解，不作为已验证的中文版施测工具。

未知不是0；不得从诊断、年龄、亲属印象或总分倒推回答。每项按印出分值计入一次，29项等权相加，不乘因子载荷、不删题、不反向计分。算法及来源差异见 [contract.md](references/contract.md)。

运行成功输出 `out/report.md` 与 `out/result.json`。缺项、错误单位、非整数、超范围或读不了文件时退出3并输出 `out/problems.json`，清除旧结果。先把缺项和错误告诉本人，不在错误报告里给出总分。

每份报告开头必须保留论文卡片，显示预印本状态和版本限制。只计算逐项分与原始总分，不分正常/异常，不诊断MCI或AD，不计算因子分、标准分、百分位、变化显著性或个人发病风险。正文因子列表包含第34项，因子分标准化参数也不完整，本技能没有实现该部分。现用药不改变问卷分数。

原样保留：

> 边界: 本问卷仅描述自报寻词困难，不能诊断或排除轻度认知障碍或阿尔茨海默病，不预测个人发病概率、寿命或治疗收益；不能据此开始、停止或调整药物。

不要向用户索要全文、补充材料、PREVENT-AD队列数据或代码。运行不联网，计分常数已固定在 `scripts/presets.py`。这个自报问卷没有干预效应模型，不提供 `--targets`；减少求助、压低回答不能解释为健康改善。
