---
name: smartme-you-global-performance
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Summarizes one complete SmartMe&You session by averaging the seven task
  accuracies and reaction times separately. Use when a person has their SmartMe&You task results and
  wants a Chinese summary of cognitive-game performance.
---

# SmartMe&You七项游戏总体表现

适用于已有原平台同一轮七项任务结果的人。需要每项正确率和反应时，共十四个测量值。
本技能只汇总已有记录，不实施游戏、不接收其他反应速度游戏来替代。

```bash
python3 scripts/personal_report.py --measurements session.csv --out out
```

CSV表头为`marker,value,unit`。任务编号必须与SmartMe&You原平台的1–7对应；
每项填写`task_1_accuracy_pct`、`task_1_reaction_time_ms`，依此至任务7。
正确率单位为`%`；若输入0–1比例，明确写`1`，乘100换算。
反应时单位为`ms`，也接受`s`，乘1000换算。支持`Task #01 accuracy`、
`Task #01 reaction time`、`任务1正确率`、`任务1反应时`等对应别名。
不能将漏答任务、无有效反应时或未测项目填0。

`--age`（岁）和`--sex`（male/female或男/女）可省略，仅作上下文；不做年龄或性别校正。
记录须来自同一个人、同一轮和同一测试配置，不能将多日记录拼成一轮。
缺项、非数值、错误单位、冲突记录或超范围输入时退出3，并写`out/problems.json`和中文说明。
正常输出`out/report.md`及`out/result.json`，分别给出总体正确率和总体反应时。

不要求用户提供论文、补充文件、研究队列或EEG文件；计算所需等权平均规则已内置。
公开数值核对见`references/contract.md`：表S11逐任务组均值对应表3总体组均值，
不是某位受试者的十四项原始记录。研究数据尚未公开下载。

报告先放论文卡片，保留逐任务明细和以下边界原句：

> 本报告只汇总同一轮SmartMe&You七项任务的实测表现，不能诊断认知障碍、推算MMSE或脑电指标，也不能预测认知下降或治疗效果；不能据此开始、停止或调整药物。

不把组均值、AUROC、敏感度或特异度当作个人正常阈值、患病概率或疗效。
这是一轮测量的描述性汇总，不是可设生活方式目标的风险方程；不提供目标优化。
