---
name: caide-dementia-risk
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes the CAIDE midlife dementia risk score and its published twenty-year
  probability, with an optional APOE ε4 model and user-supplied target scenarios. Use for
  CAIDE、痴呆风险评分、中年血压血脂与认知风险, when the person has midlife measurements and education/activity
  information.
---

# CAIDE 中年痴呆风险

用 Kivipelto 等发表于 The Lancet Neurology（2006）的表2积分和方法段方程，计算约20年后痴呆的模型概率。默认基础版；只有用户明确选择含APOE版且有已知ε4状态时才用 `--model 2`。不要求检测APOE来完成基础版。

用户命令：

> 用我的中年体检数据、受教育年数和活动情况算CAIDE痴呆风险，列出每项积分；如果我提供目标，再比较模型数值变化。

## 输入与执行

把同一中年时间点的测量保存为 `marker,value,unit` CSV，包含 `education_years`、`sbp_mmhg`、`bmi_kg_m2`、`tc_mmol_l`、`active`。单位、别名、范围和换算以 `skill.json` 为准。不要把不同时期的数据混合。

- `--age` 是测量时已满的整数周岁，支持39–64岁；不能拿晚年当前数据冒充中年数据。
- `--sex` 用 `female`/`女` 或 `male`/`男`，对应论文分类。
- 教育为已完成的整数年数；不自动舍入。
- `active` 只接受0或1。1表示闲暇活动每周至少两次、每次至少20–30分钟、并出汗和气喘，其余为0。先核实定义，不把活动次数直接填进去。
- 模型2额外需要 `apoe_e4`：0为非携带者，1为携带者；未知不能填0，ε4/ε4也填1。
- 缺值、错单位、范围错误或分类不清楚时停止；退出码3并读取 `out/problems.json`，让用户补齐自己的数据。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 50 --sex female --out out
```

模型2追加 `--model 2`。目标情景追加 `--targets targets.csv`，表头同上，只能提供收缩压、BMI、总胆固醇、活动状态中的部分或全部；禁止改变年龄、性别、教育或APOE。目标由用户提供，技能不生成治疗目标。

## 输出

`out/report.md` 以论文卡片开头，含积分明细、总分、连续积分方程的20年概率及论文筛查积分线。`out/result.json` 给出同一结果。表3的分组发生率不作为个人公式概率。

`out/levers.json` 始终输出离散阈值信息；有目标时再输出逐项及共同替换结果。分档内变化为零不表示健康无收益，跨阈值的模型变化也不等于因果效应。

不要向用户要论文PDF、补充表、代码或原始队列。本技能已冻结所需参数。全文与访问限制见 `references/claims.md`，复现依据见 `references/contract.md`。

每份报告保留原句：

> 边界: 这是芬兰中年幸存者队列的观察性风险模型，适用对象为基线39–64岁且存活至约20年后的人；不能诊断痴呆、保证个人未来结局或直接代表中国人群风险。目标情景的模型变化不是干预效果，不能据此开始或停用药物。
