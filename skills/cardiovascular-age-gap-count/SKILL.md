---
name: cardiovascular-age-gap-count
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional.
  整理本研究模型已经算出的心电图、心脏磁共振、颈动脉超声及眼底照片年龄，计算各自与检查时实足年龄的差，并统计严格超过论文模态阈值的数量。适用于用户已有该研究四模态模型输出、希望了解分模态年龄差时；不适用于从原始影像预测年龄或替换为其他心血管年龄模型。
---

# 四模态心血管年龄差与加速模态计数

使用 Choi 等 medRxiv 2026 年 7 月 8 日 v2（DOI: 10.64898/2026.04.22.26351478）的描述性规则。
预印本，未经同行评审。模型权重和代码尚无可用发布链接，不能从原始信号或图像生成年龄。

## 用户命令

“我有这项研究模型算出的四种心血管年龄和各次检查时年龄，请计算年龄差与加速模态数。”

## 输入与执行

先核实年龄来自本研究相应模型。只有原始心电图、影像、常规体检或其他模型的年龄时，说明缺少研究模型输出，不用其他模型代替。
用户提供自己的 CSV/TSV，表头 `marker,value,unit`，四种模态均需模型年龄和检查时实足年龄：

| 模态 | 模型年龄键 | 检查时实足年龄键 |
|---|---|---|
| 心电图 | ecg_age_years | ecg_chronological_age_years |
| 心脏磁共振 | cmr_age_years | cmr_chronological_age_years |
| 颈动脉超声 | carotid_age_years | carotid_chronological_age_years |
| 眼底照片 | fundus_age_years | fundus_chronological_age_years |

单位为 `a`（年、岁、years），或 `mo`（月，精确按 1/12 年换算）。按别名填写时必须写单位。
模型年龄范围 0–150 岁、实足年龄范围 18–110 岁仅为录入防错，不代表已验证人群。

```bash
python3 scripts/personal_report.py --measurements /path/to/ages.csv --out /path/to/out
```

只有各模态在同次就诊采集且对应实足年龄缺省时，可用 `--age` 填共用的检查时年龄；显式填写的各模态年龄优先，错误值不会被覆盖。不同日期的检查应分别填对应年龄，不能使用今天的年龄统一相减。`--sex` 可选，仅作背景。

四模态不齐、单位不匹配、超范围或非有限数字时，退出码 3，写出 `problems.json` 和带论文卡片的说明报告，不输出计数或部分结果。缺项不能按零处理。
成功写出 `report.md` 与 `result.json`，包括四个年龄差、四个 0/1 标记和一个计数。

## 计算与解释

年龄差为模型年龄减去对应检查时实足年龄。只有严格大于该模态 MAE 才计入；相等不计入。阈值唯一维护于 `scripts/presets.py`，来源和版本见 `references/contract.md`。
不把模态合成为全身年龄，不给疾病概率、寿命、风险倍数或用药建议；不把人群 MAE 当作个人置信区间。
不提供 `--targets`：输入为不可直接干预的研究模型输出，此方法没有把生活方式目标映射到年龄变化的模型。

报告开头保留论文卡片与预印本状态，并原样保留：

> 边界: 本结果仅按预印本的描述性规则整理本研究模型已算出的年龄；阈值不是临床诊断界值，不能预测个人发病概率、寿命或干预效果，不能据此开始或停用药物。

## 公开材料与验证

运行完全离线，不向用户索要论文、补充表、UK Biobank 或 All of Us 数据。补充材料和公开代码是否发布由技能维护者核查。
正文给出所有后处理常数，但未找到个人输入与输出成对的印出算例；测试是常数核对与合成边界检查，不能当作论文算例复现。验证保留 draft。

参见 [产品合同](references/contract.md)、[证据核查](references/claims.md) 和 [来源记录](references/sources.md)。
