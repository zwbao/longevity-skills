---
name: cnsvs-cognitive-age
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Converts valid CNS Vital Signs age-adjusted standard scores into domain-specific
  cognitive-equivalent ages and age gaps using published years-per-point factors. Use for a woman aged
  18–90 who has a CNS Vital Signs report and wants to understand its age-equivalent interpretation or
  compare hypothetical scores. Does not accept raw scores, MoCA, MMSE, percentiles, or a global
  Neurocognition Index as interchangeable inputs.
---

# CNS Vital Signs 认知等效年龄

用 McFarland 与 Valera（2026，medRxiv 预印本）的补表 S12，将个人的有效标准分换算为各领域认知等效年龄。预印本，未经同行评审。测验表现的年龄等效值不是大脑实际衰老。

用户命令：

> 用我的 CNS Vital Signs 报告、实足年龄和性别，算各领域认知等效年龄及年龄差，注明预印本和限幅。

## 输入与执行

只接收 18–90 岁女性的 CNS Vital Signs 年龄校正标准分。原研究对象为经历伴侣身体暴力的女性，不要求用户填写暴力事件或受伤次数；报告保留这一人群限制。

从用户自己的报告整理 `marker,value,unit` CSV。每个分数必须配对原报告该领域的 Validity Indicator：`1` 为有效，`0` 为无效，未知时不猜。例：

```csv
marker,value,unit
psychomotor_speed_score,86.2,score
psychomotor_speed_valid,1,1
```

这是格式示例（分数取自论文的组均分），不能当成用户自己的数据。其他领域的键、中文名和别名见 `skill.json`。可只交一个领域，不补零、不要求凑齐全部领域。每个交来的领域都须通过有效性核查。

```bash
python3 scripts/personal_report.py --measurements scores.csv --age 40 --sex female --out out
```

只有用户提供想比较的标准分情景时加 `--targets targets.csv`；同样使用 `marker,value,unit`，仅列当前已有有效分数的领域，不再列有效性。年龄固定，情景只改变分数，不表示治疗效果或恢复承诺。没有情景也会输出当前各领域的数学敏感度。

输出 `out/report.md`、`out/result.json` 和 `out/levers.json`。错单位、超范围、缺少年龄/有效性、无效测验或其他测验名称，均退出 3 并写 `out/problems.json`；没有个人计算结果。分数范围 -100 至 200 只是录入保护，不能用作临床阈值或替代测验的有效性标记。超出范围请核对原报告，不截断分数。

## 资源与解释

系数已冻在 `scripts/presets.py`，运行不联网。不得要求用户提供论文、补表、常模数据库、公开数据或作者代码。来源、附件核查和复现范围见 `references/contract.md`、`references/claims.md`。

报告以论文卡片开头，逐领域保留原标准分、等效年龄、年龄差和限幅状态。年龄限幅为 18–90 岁。简单注意及社会敏锐度等平缓年龄斜率领域的年数不宜作精确解释；不要合并各领域，也不要为全局认知计算年龄。无效标记不证明缺乏努力，可能与严重认知困难有关。

复现测试仅核对精神运动速度的限幅前线性变换。预印本状态始终为 draft；不把人群差异、置信区间或损伤次数关联当成个人诊断、归因或法律判断。

每份报告必须原样保留：

> 边界：预印本，未经同行评审；结果只是 CNS Vital Signs 年龄校正标准分的年龄等效换算，不是大脑实际衰老年数，不用于诊断脑损伤、痴呆或判断个人能力、可信度及法律责任；不能据此开始或停止药物。
