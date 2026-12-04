---
name: vastus-lateralis-performance-contrast
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes same-condition gait-speed differences and 30-second sit-to-stand
  expected-count ratios from admission ultrasound-derived vastus lateralis thickness relative to an
  explicitly chosen reference. Use for adults aged 65 or older with acute admission-related walking
  limitation and matching ultrasound measurements, when interpreting muscle thickness and physical
  performance. Preserves sex-specific gait-speed associations and does not estimate recovery or
  clinical outcome risk.
---

# 股外侧肌超声厚度与身体功能对比

先核对人群与扫描方法，再读取个人测量。研究为 Phillip 等，GeroScience，2026，
DOI: 10.1007/s11357-026-02384-8。用途是同条件的模型对比。

## 输入与适用条件

用户提供入院肌厚、明确指定的参照肌厚、年龄、论文模型使用的性别。
测量表列为 `marker,value,unit`；厚度接受 mm 或 cm，cm 精确乘以 10。
别名填写时必须注明单位。参照必须由用户指定，不能自动采用队列均值，
不能把不同性别、年龄或随访时点的两个人直接当成配对比较。

`--eligible 1` 表示以下条件已由用户资料核对，不能默认为 1：

- 年龄至少 65 岁，急性住院时有步行受限，住院前仍可步行；不适用于入院时完全无需助具独立步行者或住院前不能步行者。
- 不存在研究排除的重度认知障碍（如痴呆或谵妄）、终末期疾病、临床不稳定（Early Warning Score >7）、近期大手术或急性下肢骨折、不能安全活动的情况；筛查在入院 48 小时内、体重不超过 165 kg。
- 使用入院 48 小时内的优势腿股外侧肌超声：仰卧伸膝休息约 5 分钟，按大转子至胫股关节线距离的 65% 位置对齐探头远端，纵切、最小压力、充分凝胶；三次重新放置探头取图，测浅深腱膜之间垂直于深腱膜的距离，取均值。

`--eligible 0` 或未提供时不计算。若不确定适用条件，先补齐信息，不要猜测。
不接收股直肌厚度、大腿总厚度、横截面积、其他位置扫描或住院后复测来替代。
1–60 mm 与年龄上限 120 岁只是输入检查范围；论文未公布肌厚实测范围或最大年龄。

## 执行

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 84 --sex female --eligible 1 --out out
```

输出 `out/report.md`、`out/result.json` 和 `out/levers.json`。
缺项、单位错误、超范围或条件未确认时退出码为 3，写 `out/problems.json`，
移除上次结果并说明要补什么。不得用零填补缺项。

可附加 `--targets targets.csv`；列格式相同，只接受 `vl_thickness_mm` 或其别名。
它表示用户给定的假设入院肌厚，参照固定。`levers.json` 包含当前输入的敏感度、
目标情景结果和各目标单独替换的模型差异。不能把目标值说成建议的肌厚、
把关联说成可通过训练获得的效果或将它用于两次扫描的康复评价。

## 输出解释

女性步速斜率来自补充表 3 主效应；男性由主效应与交互项相加。
男性关联未达到统计学显著，缺少协方差因此不计算男性区间。
起立次数比使用补充表 4 的共同斜率。负厚度差时区间端点要反序。
固定年龄、BMI、性别、试验组别和评估时点，因此不要求个人 BMI、试验分组或具体随访时点来计算厚度对比。

报告先呈现论文卡片，再呈现个人结果；区间是系数传播区间，不是个人预测区间。
禁止报告绝对步速、绝对起立次数、恢复速度、住院时长、跌倒概率或死亡概率。
不向用户索要论文、DOCX、队列数据或代码；所需系数已经冻结在 `scripts/presets.py`。
核查记录见 `references/contract.md`、`references/claims.md` 和 `references/supplementary-tables.md`。

每份报告必须保留：

> 边界：这是急性住院且有步行受限老年人群中的观察性关联换算，不是个人实际步速、起立次数、恢复速度、跌倒或死亡风险预测；肌厚情景变化不代表增肌干预效果，不用于诊断或用药决策，不能据此开始、停用或调整药物。
