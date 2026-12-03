---
name: frailty-mortality-index
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the printed Frailty Mortality Index (FMI) weighted sum from age, current
  smoking, body weight, physical function, an existing SF-12 mental component score, an existing
  Charlson Comorbidity Index, and hospitalization history. Use when a person asks to calculate FMI or
  explore their specified input changes. Reports the uncalibrated formula sum and its limitations in
  Chinese; does not assign frailty categories or mortality probabilities.
---

# FMI 图示公式

用户命令：`用我的体能、体重、问卷得分和病史，算FMI图示公式，并说明哪些地方还不能解读。`

来源：Vilar Geraldi 等，Nature Communications，2026，doi:10.1038/s41467-026-75176-5，图1c。

先说明这是尚未复现个人示例的原式加权和，不是已验证的临床衰弱评估。不能把数值放入表1的FMI分布，也不能套用“无、轻、中、重”四分位标签。

## 收集个人数据

CSV 表头为 `marker,value,unit`。项目名、别名、范围和单位见 `skill.json`。原式含八项；步速由两次计时换算，测量文件因此有八行，加上命令行年龄。

- 年龄和性别。模型来源是75–80岁、可行走的瑞典社区居住女性，其他人群会标记超出范围。
- 当前吸烟：0=否，1=是；不填包年。
- 已经计分的 SF-12 心理成分 MCS；不把12题相加，不用身体成分 PCS 或其他心理量表替代。
- 已有报告中的疾病加权 CCI；不用加龄版 ACCI，也不在这里从病名自行补权重。
- 舒适速度走10米，在第2米开始计时、第8米结束，重复两次，分别输入这段6米的秒数。脚本先各算步速，再取两次速度的平均。不能输入全10米时间，不能用中国验证队列的5米测法替代。
- 30秒坐站整次数：45厘米椅子、双臂交叉于胸前。不输入五次起立耗时。需要协助或无法安全测试时不强行测量，也不补零。
- 体重：两次连续测量均值，kg；也接受g或lb。
- 基线前住院史天数，同时保留统计窗口与记录来源。论文没有交代回溯窗口；不要默认一年或终生。无法提供窗口和来源时停下来补资料。即使已注明，也不能声称与研究完全同口径。

这条技能的数据类型是个人体能测量、体重、问卷成分分数和病史；不需要粪便、肠菌检测、组学、公开队列文件、论文PDF或补充表。不要向用户索要这些公开文件。

## 运行

```bash
python3 skills/frailty-mortality-index/scripts/personal_report.py \
  --measurements measurements.csv --age 78 --sex female \
  --hospital-window '本人记录的基线前住院史窗口和来源' --out out
```

只有用户已经明确指定比较值时才加 `--targets targets.csv`，使用相同表头。可比较体重、吸烟状态、坐站次数、两次步行计时及心理成分分数。年龄、CCI和既往住院史不是目标。不给默认目标，不通过负的体重系数建议增重。

成功生成 `out/report.md`、`out/result.json` 和 `out/levers.json`。后者包含当前值、数学敏感度及指定目标分别/一起代入后的变化。缺项、错单位、非法分类值或非法目标时退出3，写 `out/problems.json`，结果置空且清除旧情景输出。个人助手据此说明需补的测量。

每份报告以论文卡片开始，保留验证缺口、住院史口径和适用人群提示，以及以下边界句：

> 边界：这是观察性研究中图示公式的暂定计算，尚未复现论文的个人FMI数值；不用于诊断衰弱、估计死亡概率或寿命，也不能据此开始或停止用药。模型分数变化不等于干预效果，体重项为负不意味着应增重。

参数出处、产品范围及验证缺口见 [contract.md](references/contract.md)；全材料核查见 [claims.md](references/claims.md) 和 [sources.md](references/sources.md)。
