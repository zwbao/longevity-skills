---
name: ecg-age-deviation
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes signed and absolute ECG age deviation from an already calculated raw ECG age
  and chronological age, and applies the paper's research high-error threshold. Use when a person has
  an ECG-derived age and asks about 心电年龄偏差、心电年龄差 or absolute ECG age deviation. Requires the
  uncorrected prediction from the paper's ECGFounder plus ElasticNet method; does not infer age from
  an ECG image or waveform.
---

# 心电年龄偏差

用户交已算出的原始心电预测年龄及同次检查的实足年龄。先确认预测来自本文 ECGFounder + ElasticNet 方法、未经年龄偏倚校正；保留模型版本、训练队列、导联配置和检查日期等来源信息。若只有校正后年龄、年龄加速值、其他时钟年龄或来源不明的数字，先澄清，不能代入此读出。

表格列为 `marker,value,unit`，一行 `raw_ecg_age_years`。单位 `a`、岁、年、years 等均代表年；`mo` 按十二个月为一年转换。实足年龄通过 `--age` 传入，单位为岁。小数可保留。原始模型预测不必为整数，也不截断负预测值。

```bash
python3 skills/ecg-age-deviation/scripts/personal_report.py --measurements measurements.csv --age 60 --out out
```

`--age 60` 是命令演示，必须换成该次心电检查时的实足年龄。不要使用今天的年龄替代历史检查年龄。无需性别参数；本读出不重新训练上游模型。

脚本生成中文 `out/report.md` 和 `out/result.json`：有符号年龄偏差、绝对年龄偏差、是否超过研究高偏差界值。严格大于才进入高偏差组；未超过不代表健康。来源对应 12 导联、6 导联或单导联时均保留其配置，但分档不能解释为不同设备已获临床验证。

缺项、错误单位、非有限数字、超出录入防错范围或文件无法读取时退出码为 3，写出 `out/problems.json` 和含论文卡片的说明报告，不生成计算结果。不代填缺项。

公开材料与定义已核查并记在 `references/`。不得向用户索要论文 PDF、补充表、参考队列、基础模型权重或训练数据；本技能离线运行，也不向作者应用上传个人心电资料。

该方法只有已算出的年龄和实足年龄作为输入，不包含可设定生活方式目标的预测变量；不提供 `--targets` 或干预敏感度。预印本仍为 draft，测试只核查印出的阈值和接口行为，不声称复现个人示例或疾病富集分析。

报告必须保留以下原句：

> 边界: 这是预印本的研究性年龄偏差读出，不是心血管疾病诊断、个人死亡风险或治疗目标；负偏差不等于更健康，未超过界值不排除疾病，不能据此开始或停用药物。
