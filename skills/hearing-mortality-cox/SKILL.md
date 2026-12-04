---
name: hearing-mortality-cox
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares two explicitly specified hearing-loss profiles using the printed covariate
  hazard ratios of an individual-participant-data Cox model. Use for hearing-test results, hearing-aid
  status, and questions about hearing-related mortality associations. Produces Chinese relative-hazard
  reports and optional scenario comparisons; does not estimate absolute mortality or lifespan.
---

# 听力相关死亡危险的情境比较

用户命令：把我的听力检查、年龄、性别和病史与我指定的参照资料比较，按听力死亡危险模型生成中文报告。

采用 Li 等，The Lancet Healthy Longevity，2026，附表4 p13 的 IPD 模型。
只计算资料完整、年龄20–97岁且较好耳四频平均听阈至少20 dB HL的两个情境。
该保守听阈范围来自正文对助听器次级分析的限定，不代表原表样本范围已完全澄清。

先按 [输入说明](references/inputs.md) 整理用户自己的数据。双方资料均须明确，
不能把未知病史当作没有，不能自行设定“健康参照”，不能从摘要中的分类HR拼接模型。
只实现附表4 IPD系数；不自动改用挪威模型或正文表2、表3。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 60 --sex female --out out
```

年龄和性别来自用户档案；示例中的数值是演示，运行时替换。测量CSV表头为
`marker,value,unit`，同时含当前资料和以`reference_`开头的全部参照资料。
参考的年龄与性别也必须显式给出。不要向用户索取论文PDF、附表、NHANES资料或其他队列文件。
系数已冻结在`presets.py`，原文出处见 [合同](references/contract.md)。

用户明确提供情境目标时，可追加`--targets targets.csv`，列格式相同。
只接受当前听阈、BMI、吸烟状态和助听器使用；参照保持固定，不自动把病史清零。
不得建议通过增重、增加噪声暴露等方式追求较低模型值，也不得把助听器相关HR解释为治疗效果。

正常运行生成`out/report.md`、`out/result.json`、`out/levers.json`。
缺项、错单位、非有限数值、越界或分类编码错误时退出3，并生成`out/problems.json`；
根据其中的中文说明告诉用户需要补哪项资料或确认哪个单位。失败时删除上次结果，避免误读旧数。

报告以论文卡片开头，列出双方资料、相对危险比、暂定状态与限制。
暂定原因是没有完整个人预测的印出示例；单项HR测试只是转录和计算核对。
报告必须原样保留：

> 边界：这是观察性队列中附表4模型的关联性换算，不是个人绝对死亡概率、预期寿命或改变听力、体重、吸烟和助听器使用后的因果效果；不能据此开始、停用或调整药物，也不据此决定助听器的使用。

开发验证：`python3 -m tools.lsk test hearing-mortality-cox`（仓库根目录）。
