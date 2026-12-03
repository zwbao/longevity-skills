---
name: evening-bright-light-duration
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes exposure-only eye-disease hazard contrasts from a person's average daily
  time above 2250 lx during 20:30–23:30, using the published evening-light duration model. Use when a
  user has personal light-sensor duration summaries and asks about evening bright light, ocular aging,
  or a comparison with a self-selected exposure duration. Reports cohort associations and their
  intervals, including uncertainty for AMD; does not estimate individual disease probabilities or
  causal benefit from changing lighting.
---

# 晚间强光暴露时长

用本人一周个人腕部光照记录的时长汇总，按 Wu 等（GeroScience，2026）表 3 换算人群关联。
输入属于可穿戴数据，不是常规化验。表中系数已随技能提供，无需联网运行。

## 命令

将 `SKILL` 设为本文件所在目录：

```bash
python3 "$SKILL/scripts/personal_report.py" --measurements LIGHT.csv --out out/
```

`LIGHT.csv` 表头为 `marker,value,unit`。必需项目 `evening_over_2250_lx_h`：
每天 **20:30–23:30** 内照度**严格超过 2250 lx** 的日均时长；单位 `h`，也接受 `min` 或 `s`。
别名、精确换算系数和范围在 `skill.json`。使用中文或英文别名时必须填单位；规范键自带小时含义。

应由设备记录或经过核对的汇总取得该数，不能从单点照度、屏幕亮度、整晚平均照度或全天强光时长猜出。
原研究测量一周，并做校准、未佩戴排除及平滑。本技能只接收已经形成的对应时长汇总，不能直接读 CWA、PDF 或图像。
缺失记录不能当作零小时；记录窗口或阈值不匹配时，先取得正确汇总，不能换一个叫法继续计算。
论文方法对时长使用 20:30–23:30；平均照度分析使用 20:00–23:30，两者必须区分。

`--age` 与 `--sex` 可选，只作上下文；未知时不补默认值。
`--targets TARGETS.csv` 可选，表头和项目与测量文件相同，由用户指定时长情景；不自动设定目标。
脚本总会输出 `out/levers.json` 的局部敏感度，提供目标时另含目标结果和目标相对当前的关联。

## 解释与边界

输出 `out/report.md`、`out/result.json`、`out/levers.json`。
输入缺失、错误单位、超出每日窗口时长或非有限数值时，退出码为 3，输出 `out/problems.json`，不输出计算结果。
中文报告先给论文卡片，再给测量和关联。必须保留：

> 边界: 这是观察性队列的暴露时长关联换算，不是个人发病概率、诊断或因果获益；不能据此开始、停用或调整药物，也不能将零暴露解释为没有眼病风险。

零小时是工具的比较基准，不是安全值或建议目标。AMD 的该条件估计区间跨过 1，不能写成所有眼病均增加。
各结局有重叠，不能把危险比相加；不能用于已有眼病的进展预测。
不将主分析最高照度十分位的 HR 套到所有大于 1000 lx 的个人，也不将低于 1000 lx 都设成原研究的最低 50% 参照组。
不输出闭角型青光眼，因为正文表 3 与补充表 S23 的对应系数不一致。
不要求用户寻找 UK Biobank、论文、补充表或作者代码。

方法及取舍见 [references/contract.md](references/contract.md)，材料核对见 [references/claims.md](references/claims.md)。
