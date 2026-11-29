---
name: cd8-klrg1-helios-classification
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates CD8+ T-cell populations A–I and an unclassified remainder from one person's
  laboratory-gated CD45RA, CD28, KLRG1 and Helios joint phenotype counts. Use for CD8
  亚群比例、KLRG1/Helios 联合流式表型 or describing immune-cell composition. Requires complete joint counts
  including explicit zeros; does not interpret raw fluorescence, infer marker co-expression from
  marginal percentages, or predict immune age or vaccine effectiveness.
---

# CD8+ T 细胞联合表型分群

采用 Schenk 等在 Aging Cell（2026）图 1、图 5 的 A–I 定义。
收到个人流式检测报告时，先确认已有完整的四标志物联合表型计数。
Helios 是胞内检测；常规血常规或仅 CD4/CD8 比例不足以运行。

在本技能目录运行：

```bash
python3 scripts/personal_report.py --measurements measurements.csv --out out
```

## 输入准备

CSV 表头为 `marker,value,unit`。每行是一种联合表型的整数细胞事件数，
`unit` 填 `1`（无量纲计数）；不接受百分比、每微升细胞浓度或荧光强度。
这四个标志物各自的阳性率不能推算它们在同一细胞上的共同表达。

要求同一次、同一未刺激样本的活单细胞淋巴细胞中 CD3+ CD8+ T 细胞，
由实验室完成四项阴阳性判定、补偿及门控。脚本不设通用荧光阈值，不读取原始 FCS。
全部事件都应完成判定，不能把不确定、缺测或未检测当成阴性。

`marker` 使用 `cd8_<pattern>_count`，pattern 顺序固定为
**CD45RA、CD28、KLRG1、Helios**；`p` 是阳性，`n` 是阴性。
每一种都须填写，包括已测得的零，不能用零补未测数据。

| pattern | 图中分类 | pattern | 图中分类 |
| --- | --- | --- | --- |
| nnnn | G | pnnn | H |
| nnnp | 未分类 | pnnp | I |
| nnpn | G | pnpn | H |
| nnpp | 未分类 | pnpp | I |
| npnn | D | ppnn | A |
| npnp | D | ppnp | A |
| nppn | E | pppn | B |
| nppp | F | pppp | C |

例如 `cd8_ppnn_count` 对应 CD45RA+ CD28+ KLRG1− Helios−。
`skill.json` 还列出带标志物名称的中英文别名。无法提供联合计数时，
说明缺少哪种检测或导出数据；不要用群体平均、父门百分比或散点图估读替代。

可选 `--age`（岁）、`--sex` 仅记录输入上下文，不改变结果。
这不是可按输入目标优化的风险模型，不提供 `--targets`。
不用向用户索要论文、补图、补表、研究队列或公开数据库；规则已随技能保存，运行离线。

## 报告

读取 `out/report.md` 和 `out/result.json`，报告先呈现论文卡片，再列出
每类计数及占全部 CD8+ 细胞的百分比。分母包括未分类事件，九类不强制合计为全部。
退出码 3 时读取 `out/problems.json` 并解释需补测或修正的项目；本次不输出结果数值。

分群定义齐全，但尚未复现完整的论文个人比例实例，报告须保留暂定状态。
采用正文及图 1、图 5 的一致定义；补图 3a 的 CD28 分支冲突见
`references/contract.md`。不得把论文群体功能模式写成用户已检测到的功能，
不得生成个人正常范围、免疫年龄、CMV 诊断或疫苗反应概率。

每份报告必须保留：

> 边界: 本报告仅按论文表型规则描述该次样本的 CD8+ T 细胞组成；不诊断免疫衰老，不计算免疫年龄，不预测个人感染风险或疫苗效果，不能据此开始、停止或调整药物及疫苗。

材料清单、样本与证据限制见 `references/claims.md`。
