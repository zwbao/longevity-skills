---
name: cg05917797-median-comparison
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares a person's processed blood cg05917797 DNA methylation M-value with the median
  printed in the WHIMS survival figure. Use when someone provides this site's blood M-value and asks
  about its relation to the dementia study. Reports position relative to the printed median, with an
  unassigned equality case, and explains population and measurement limits in Chinese.
---

# cg05917797 血液甲基化中位数对照

将个人数据与 Maihofer 等 medRxiv 2026 的图 2 印出中位数比较。只输出相对位置；它不是临床风险分层模型，也不提供个人发病概率。

## 用户命令

“用我的外周血 cg05917797 甲基化 M 值，对照这篇痴呆研究的中位数。”

## 输入与运行

用户只提供自己的测量。需要外周血 cg05917797 经质控及与论文兼容的预处理后得到的 **M 值**，不是 β 值、百分比、IDAT 原始强度或脑组织测量。代理先核对检测报告的组织、尺度和预处理说明；不能确认时先说明缺项，不能把 β 值改名为 M 值。普通体检没有这个项目。

CSV 表头是 `marker,value,unit`。名称使用 `cg05917797_m_value`、`cg05917797 M-value` 或 `cg05917797甲基化M值`；无量纲单位写 `1`。不接受只有位点名称、没有 M 值尺度说明的名称。不对 β 值自动转换，接受单位的换算表为空。

```bash
python3 scripts/personal_report.py --measurements /path/to/measurements.csv --age 70 --sex female --out /path/to/out
```

`--age` 和 `--sex` 可省略，只用来说明与中位数来源人群的差异，不改变比较结果。输出 `report.md` 和 `result.json`；缺少测量、单位错误、超范围或无法解析时退出码为 3，并输出 `problems.json`，全部结果置空。

阈值及边界以 `scripts/presets.py` 为准。恰好等于印出中位数时标为归属未确定，不能自行使用大于等于或小于等于规则。印出值的舍入也可能影响附近数值的原始分组。

## 来源与限制

全文、补充方法和补图由技能维护者核对；用户不需要提供论文、补充表、研究队列或公共数据库文件。补表 1–6 和补充数据 1–3 未取得，检索经过记于 `references/claims.md`。这些文件不用于当前仅需图 2 中位数的比较；不延伸实现 Cox 风险预测。

验证仍为 draft：图中有中位数注释，没有可复现的个人预测算例。常数抄录测试不冒充论文算例。该标志物没有经本研究建立的可操作干预目标，因此不提供 `--targets` 或 levers。

每份报告从论文卡片开始，保留以下边界原句：

> 预印本，未经同行评审；这里只对照研究中印出的血液甲基化中位数，不提供个人痴呆概率、诊断或治疗建议，不表示改变甲基化就能改变痴呆风险，不能据此开始或停止用药。
