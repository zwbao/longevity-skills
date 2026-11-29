---
name: som-metabolic-subgroups
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Maps a person's pre-standardized metabolic measurements to seven published SOM patterns
  using frozen module weights and prototype vectors. Use for metabolic subgroup questions when
  compatible age- and sex-standardized data already exist. Supports a single sampling age from 0 to 49
  years; reports a descriptive projection, not biological age, diagnosis, individual disease risk, or
  an intervention target.
---

# 个人代谢模式映射

仅在用户已有**按研究流程预先标准化**的个人测量时调用。普通血脂、血糖报告上的浓度不能直接填入；也不能从参考区间、单人数据或本技能的原型推算 z 分数。确认数据提供方按队列、采样年龄、性别分批处理，并记录对数转换和标准化出处。无法核实时说明数据条件不满足，不生成分组。

用户命令：

```bash
python3 scripts/personal_report.py --measurements my_standardized_metabolism.csv --age 30 --sex female --out out
```

CSV 表头为 `marker,value,unit`。`--age` 是**采样年龄**，不是当前年龄；`--sex` 为 `male` 或 `female`。输入是一次采样，使用 `skill.json` 中以 `_z` 结尾的键，单位 `1`。例如 `bmi_z` 是已标准化体质指数，绝不是 BMI 原值；`schol_z` 与 `schol_nmr_z` 分别代表临床和 NMR 测量，不互相替代。

脚本按采样年龄选择 a（0至不足3岁）、b（3至不足12岁）、c（12至不足19岁）、d（19至不足40岁）、e（40至49岁）原型块。该块用到的每一个模块成分和单项都须提供，缺项退出3并写 `out/problems.json`。原型所用的项目由冻结表决定；不要为了凑齐输入而将临床值冒充NMR值、重估模块权重或补0。未使用的其他年龄块不会补齐。多次采样分别运行，不把各次分组汇总成论文的终生轨迹标签。

技能自带公开的模块权重和原型表。不得向用户索要论文、补充表、Numero、队列原始数据或作者训练集。若用户只有原始浓度，说明本技能不能计算；不要让用户自行寻找研究常数。

报告先保留论文卡片，再解释对应的研究模式。不得将 MetDys 组名作为诊断，不输出论文的组间风险比作为个人风险。平方差仅是数学距离，没有公开的个人异常切点。该模型是无序类别投影，不提供基于类别变化的目标优化或治疗收益。

每份报告原样保留：

> 边界：这是观察性人群研究的代谢模式相似性映射，不是诊断、个人疾病风险或生物年龄；不能据此开始或停止药物，也不能据此推断改变指标就能降低疾病风险。

数据来源与实现范围见 [contract.md](references/contract.md)，全文核查见 [claims.md](references/claims.md)。
