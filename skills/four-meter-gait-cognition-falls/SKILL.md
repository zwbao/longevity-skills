---
name: four-meter-gait-cognition-falls
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Classifies adults aged 90 and older by four-meter usual-pace walk time and an existing
  professional cognitive diagnosis, using sex-specific cohort gait cutoffs. Shows the corresponding
  cohort fall incidence-rate association without predicting personal fall probability. Use for
  四米步行、90岁以上跌倒分层、慢步速与认知状态 when the measured time and cognitive assessment are available.
---

# 四米步行与认知状态分组

将个人四米计时转为步速，按论文性别切点与已有认知诊断给出四组之一；相应群体发生率比单独列为研究背景。来源为 Colcord 等，GeroScience 2026，DOI `10.1007/s11357-026-02516-0`。

## 用户命令

“我93岁，男性，四米平常步速走了8秒，医生这次评估为CIND；请按四米步行与认知方法分组，说明与跌倒的关系。”

## 输入和运行

需要同次评估的四米计时与专业认知诊断，以及年龄和论文分层性别。把个人计时整理成 CSV 或 TSV：

```csv
item,value,unit
walk_4m_time_s,8,s
```

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 93 --sex male --cognition cind --out out
```

- `--sex`：male/男 或 female/女，按论文两个性别分层选择切点。
- `--cognition`：专业评估的 none（无认知损害）、cind（认知损害无痴呆）或 dementia（痴呆）；也接受说明书列出的中英文全称。CIND和痴呆均归为认知损害。缺诊断时不填 none，不把主观健忘、单一量表分数或 MCI 标签擅自映射为 CIND。
- `--age`：90岁以下不运行；高于研究实际观察年龄上限时，报告提示外推。
- 时间接受 s、ms、min，由 skillkit 按清单换算。表格中的别名必须写单位；规范键 `walk_4m_time_s` 可省略单位。合理范围是防错规则，不是论文临床界限。

计时必须按论文流程：平常步速、中间4米计时、前0.6米加速、后1.5米减速，第一只脚过线时起止。保留并记录原有助行器使用情况。不能用其他距离、最快步速、起立行走时间或日常手环平均步速替换。无法完成者不填0或虚构时间；该技能不实现未完成测试者的敏感性分析。

没有自己的测量或认知评估时，说明需要补充的个人信息。禁止向用户索要论文、补充表、SAS输出、队列数据或代码；所需公开切点与主分析查表已经冻结在 `scripts/presets.py`，运行无需联网。

## 输出与解释

成功写 `out/report.md`、`out/result.json`。报告以论文卡片开始，给出步速、性别切点和分组，再单独说明表2人口学调整主分析的群体发生率比及置信区间。恰好等于切点时不归为慢步速；不将 none 组说成无风险。

输入缺失、非有限数值、错误单位、超范围或无效类别时退出码为3，生成 `out/problems.json` 与含论文卡片的中文说明，不生成个人结果；同一输出目录中的旧结果会清除。

这是观察性队列分层，不是个体风险方程，也不是目标优化模型。没有 `--targets` 或 levers.json；不能用跨越切点后的群体IRR差值解释个人干预收益。验证为draft：切点和表2已核对，未有印出的个人端到端算例。

每份报告原样保留：

> 边界: 本报告只按研究队列切点分组，所附发生率比是群体关联，不是你的跌倒概率或预计跌倒次数；切点尚非临床验证阈值，不能据此诊断、限制活动、选择助行器或开始、停用任何药物。

详见 [产品合同](references/contract.md) 和 [来源核查](references/claims.md)。
