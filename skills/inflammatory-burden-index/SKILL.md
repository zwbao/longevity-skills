---
name: inflammatory-burden-index
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the inflammatory burden index (IBI) from C-reactive protein and absolute
  neutrophil and lymphocyte counts, with an exploratory frailty-associated stratum. Use when a person
  asks to calculate IBI or interpret inflammatory burden from these blood tests. Produces a Chinese
  report with explicit units and evidence limits.
---

# 炎症负担指数

用同一次采血的 CRP、中性粒细胞绝对计数和淋巴细胞绝对计数，计算 IBI，并按论文的探索性切点描述分组。数据类型是常规化验；不需要甲基化或基因表达检测。

## 用户命令

“用我的C反应蛋白和血常规计算炎症负担指数，并说明这个分组代表什么。”

## 运行

测量文件为 UTF-8 CSV，表头 `marker,value,unit`。项目可使用 `skill.json` 中的中英文名称或单位明确的键名。

```bash
python3 scripts/personal_report.py --biomarkers labs.csv --out out
```

- CRP 标准单位为 mg/L，接受 mg/dL 和 μg/mL。
- 两种细胞均使用绝对计数，标准单位为 10^9/L，也接受 10^3/μL 和 /μL。不能把百分比填进绝对计数。
- `--age`、`--sex` 可选，只用于背景说明，不影响公式。原始甲基化分析对象为美国50岁及以上成人。
- 只有用户提供目标值时才加 `--targets targets.csv`，表头相同，允许只列一部分指标。不得自行设定治疗目标。
- 缺项、单位错误、越界或淋巴细胞为零时退出3，读取 `out/problems.json` 告诉用户应补充或核实的测量。

`out/report.md` 为中文报告，开头保留论文卡片；`out/result.json` 为可读出的结果。成功时还输出 `out/levers.json`，含公式对各输入的局部敏感度；提交目标时增加各目标单独及共同代入的结果。目标情景是算术变化，不表示干预能改变衰老。

## 解释要求

保持 `validation: draft` 的含义：未找到完整个人输入—输出打印示例，测试核对了印出的切点和代数性质，不声称已复现论文。

论文分组不等于临床参考区间；高组不等于衰弱或加速衰老，低组也不证明健康。不能将群体回归斜率、中介比例或遗传关联应用为个人预测。

保留报告中的单位尺度说明：正文和作者网页虽明确写mg/L，但群体汇总不一致，切点推导时的实际数据单位未核实。因此分组仅按印刷定义复述，不能视为已验证的个人判定；不得自行将切点乘除10。

禁止向用户索要 NHANES、GEO、补充PDF、B3标准化参数或作者代码。此计算无需运行时下载；来源与读取范围记在 `references/contract.md`。本技能不实现 FI、B3、DunedinPACE、药物候选排序或 FIRE-AI 的其他功能。

每份报告保留原句：

> 边界：IBI 及其分层仅用于探索性描述，不能诊断衰弱、推算生物年龄或个人衰老速度，也不能据此决定开始、停止或调整药物。
