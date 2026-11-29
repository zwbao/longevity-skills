---
name: score2-op-risk
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Estimates ten-year SCORE2-OP cardiovascular event risk from an older person's age, sex,
  blood pressure, cholesterol, smoking and diabetes history, using publication-era country groups. Use
  when an adult aged 70–89 without prior cardiovascular disease asks about SCORE2-OP or how measured
  risk factors change this model. Regional predictions remain provisional because published
  calibration tables conflict with the worked examples.
---

# SCORE2-OP 老年人十年心血管事件风险

读取 `references/contract.md`。此实现对应 European Heart Journal 2021 的 SCORE2-OP，地区风险为暂定值。

用户命令示例：

> 我75岁，女性，住在英国，没有冠心病、卒中或外周动脉病。请用我的血压、血脂、吸烟和糖尿病史估算 SCORE2-OP 十年风险；如果有目标表，也比较模型变化。

## 输入和执行

准备用户自己的 CSV，列为 `marker,value,unit`，也接受中文化验名称及显式单位。完整的合成算例：

```csv
marker,value,unit
收缩压,140,mmHg
总胆固醇,5.5,mmol/L
HDL-C,1.3,mmol/L
当前吸烟,1,1
糖尿病史,0,1
既往心血管病,0,1
```

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 75 --sex female --country "United Kingdom" --out out
```

- 年龄 70–89 岁；89 岁为本实现保守的部署上界，不是论文验证范围的精确上界。
- 性别使用论文分层，`male/男` 或 `female/女`。
- 国家按风险校准所对应的居住国家选择，不按族裔或国籍代替居住背景。支持列表见 `references/countries.md`，英语大小写不限，也支持常见中文名称。中国不在论文国家表内，不能猜测其风险组。
- 当前吸烟、糖尿病史、既往冠心病/卒中/外周动脉病分别填 0 或 1。未知不是 0；不要从一次血糖推断糖尿病史。既往心血管病为 1 时停止计算。
- 需要总胆固醇和 HDL 胆固醇分别的测量；只有 non-HDL 时不要猜两者。
- 血脂支持 mmol/L 和 mg/dL，血压支持 mmHg 和 kPa，按清单中的固定因子换算。
- 缺值、错单位、范围或人群不符时退出 3，读 `out/problems.json` 向用户说明需要补充或核对的项目；不插补。

目标表使用同样列名，允许只填收缩压、总胆固醇、HDL 胆固醇、当前吸烟中的一项或多项，添加 `--targets targets.csv`。不要自行设置目标。年龄、性别、国家、糖尿病史和既往疾病不作为目标。

输出 `out/report.md`、`out/result.json`、`out/levers.json`。无目标表时仍输出每项输入的模型敏感度；有目标表时给出逐项与共同替换的风险差（百分点）。敏感度及目标比较不是因果效应或治疗获益，不能据此推荐提高 HDL 或其他人为优化输入的做法。

## 必须保留的说明

报告以论文卡片开头，明确地区风险及目标比较是暂定结果。方法表 3 的未校准风险可复现，方法表 1 的地区参数却不能复现同表算例的最终值。不要将“部分步骤已核对”改写为“地区风险已验证”。

不输出五年风险、寿命、额外心衰住院风险、个体置信区间、风险分档或治疗获益。论文未提供足够的五年个体计算常数；五年图表不能用来反拟合常数。个人目标差不是论文结合试验相对效应估计的治疗获益。

用户只需提供个人资料；不能要求用户下载论文、补充表、训练队列、GitHub 或外部校准数据。所有使用的模型常数已冻结在 `scripts/presets.py`，运行时不联网。

每份报告保留这句：

> 边界: 本报告仅为已发表模型的暂定估计，地区校准尚未复现论文算例；不是诊断、寿命预测或治疗获益预测，不能据此开始、停用或调整药物。
