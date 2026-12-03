---
name: pf0t-age-sex-norms
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. 根据声学报告中的基频震颤突出度 PF0T、年龄和性别，计算持续元音发声的年龄与性别校正 z
  分数及常模参考值。用于“PF0T偏高吗”“声音震颤和同龄人相比怎样”等已有声学测量结果的解释；不处理录音，不用音高Hz、jitter或PAT替代PF0T。
---

# PF0T 年龄与性别常模

用户命令：

> 用我的声学报告中的PF0T、年龄和性别，看看声音震颤相对研究常模的位置。

采用 Bošković 等、GeroScience 2026（DOI: 10.1007/s11357-026-02382-w）正式论文的性别分层对数常模。

## 先核实输入

需要已测得的个人 PF0T，必须是原始半音刻度，且来自持续元音 /a/ 的 Dysarthria Analyzer 震颤追踪分析，经过质量检查。只有录音、未说明算法的手机结果、音高Hz、jitter、PAT或听感评分时，不直接运行计算；说明需要补充声学分析报告中的PF0T。论文未明确多次声学测量的个人汇总方式，不擅自平均或选取某一次结果。

年龄采用实足岁数；男性18–94岁，女性20–94岁。性别分组选male或female，不根据声音猜测。超出范围、性别分组未知或测量方式未核实，返回缺项/错误说明。

测量CSV表头：`marker,value,unit`。字段为`pf0t_semitones`，填写报告中的原始半音数值；本字段的单位代码`score`专指半音刻度（1 score=1半音数值，不改变数值）。PF0T中文或英文别名也可使用，但必须提供单位代码。不能填写ln(PF0T)或其他量纲，未检出轨迹不能写0。

## 运行

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 59 --sex female --protocol dysan-sustained-a --out out
```

`--protocol`只在核实上述测量条件后填写。年龄和性别必须替换为用户自己的记录。

正常输出`out/report.md`和`out/result.json`。输入缺失、错误单位、非数值或超范围时退出码3，写`out/problems.json`，清空旧数值结果。不要用默认测量值补齐。

## 报告内容

报告中文，标题后先放论文卡片，再给个人z分数、同年龄同性别的参考中位数（半音）和是否超过研究上侧参考线。参考中位数不是治疗目标；不输出PAT、疾病风险、生物年龄或病理诊断，不把一次测量或横断面年龄关联解释成个人衰老速度。

原文全部参数已核对，但没有同时印出个人输入及其z分数的例子，验证状态为暂定。公开数据由技能维护者负责，不要求用户寻找补充材料、模型文件、训练队列或软件源代码。

每份报告保留：

> 边界: 本结果仅将已测得的 PF0T 与研究中的年龄、性别常模比较，不诊断喉部或神经系统疾病，不估算生物年龄、个人衰老速度或治疗效果，不用于开始、停止或调整药物。

方法、常数来源、材料检查和验证缺口见[references/contract.md](references/contract.md)；研究设计、人群及文内不一致见[references/claims.md](references/claims.md)。
