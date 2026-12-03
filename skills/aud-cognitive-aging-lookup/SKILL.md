---
name: aud-cognitive-aging-lookup
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Matches age and documented lifetime alcohol use disorder history to printed population
  cognitive-aging equivalents and confidence intervals. Use for questions about lifetime AUD and
  cognitive aging at the seven published ages from 45 to 75. Preserves preprint uncertainty and
  distinguishes population associations from personal brain age or effects of changing drinking.
---

# 终生 AUD 史与认知老化等效年数

根据 Hartz 等（2026）预印本表 3 进行离线查表。输入来自个人病史或评估记录；没有明确记录时先补充信息，不自行诊断 AUD。

```bash
python3 scripts/personal_report.py --measurements history.csv --age 60 --out out
```

`history.csv` 使用 `item,value,unit` 三列，填 `lifetime_aud,1,1` 表示有明确终生 AUD 史，`lifetime_aud,0,1` 表示明确无。研究定义为最严重饮酒时期至少符合两项 DSM-5/DSM-5-TR 标准。当前饮酒量、近期不饮酒和 AUDIT-C 分数不能替代该历史状态。

年龄只能是表 3 印出的 45、50、55、60、65、70、75 岁，不取整、不插值、不外推。可选 `--sex male` 或 `--sex female` 仅校验输入，不改变结果。年龄和终生病史都不是本工具的可修改目标，因此不提供 `--targets`。

输出中文 `out/report.md` 和结构化 `out/result.json`。缺项、错单位、非二值状态、无法读取的文件或未覆盖年龄时退出 3，写 `out/problems.json`，结果字段为空。未知史不填零。

报告先放论文卡片和预印本标记，再给表 3 的总认知等效年数及人群置信区间；无 AUD 时零是参照定义，区间为空。不要将此结果加到个人年龄上称为“脑龄”。不计算流体、晶体认知年龄、痴呆概率或戒酒收益。

原文和补表已经核对，运行无需网络。不得要求用户寻找 PDF、补表、COGA 数据或模型权重。材料核查和精度限制见 [合同](references/contract.md) 与 [证据核查](references/claims.md)。

每份报告必须保留：

> 边界: 这是预印本中的人群关联查表，不是个人脑龄、认知诊断或痴呆概率；不能预测减少饮酒后的改善，不据此开始、停止或调整药物。
