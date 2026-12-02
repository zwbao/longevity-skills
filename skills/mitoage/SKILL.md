---
name: mitoage
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates the published MitoAge linear protein score from 25 quality-controlled
  natural-log SomaScan abundances and sex. Use when a person provides the matching proteomic
  measurements or asks for a MitoAge calculation. Reports the score in Chinese, identifies missing
  measurements, and compares supplied target values within the formula. Does not convert the score to
  years or clinical categories.
---

# MitoAge

为已有对应蛋白组测量的人，计算 Heimler 等发表于 npj Aging 12:158（2026）的
MitoAge 线性式。须先明确：这是暂定实现，未复现完整个人输入对应的论文预测值。

```bash
python3 scripts/personal_report.py --measurements proteins.csv --sex female --age 54 --out out
```

测量表使用 `marker,value,unit` 三列。25项均必需，完整项目、SOMAmer/SeqId、
别名和范围见 `skill.json`；系数已经保存在 `data/coefficients.csv`，不要向用户索要
补充表、论文、代码库、训练数据或模型权重。

输入须为 **SomaScan 1.3K 对应探针的实验室质控后自然对数 RFU 数值**。
例如项目名可为 `s2578_67_ln_rfu`、`MCP-1` 或 `2578-67`，单位栏写 `1`。
`1` 表示自然对数后的无量纲数，不是原始 RFU 的替代标签。先核实检测平台、探针、
质控和对数尺度；不要把原始 RFU、log2 RFU、Olink NPX、z分数或普通血检浓度
直接填写为单位1。若只有未经处理的报告，说明需要实验室提供对应的已质控自然
对数丰度；不要求用户自行寻找公共训练数据。脚本不再次取对数、不中心化、不补0、
不执行队列KNN插补；遇到缺项或错误返回3，并生成 `out/problems.json`。

`--sex` 接受 `female/女` 或 `male/男`，未知时停止；表2的男性指示变量为1，
女性为0。`--age` 可省略，仅用于说明是否超出22–92岁的研究范围，不进入公式。
当前输入的宽范围是格式检查，不是临床参考区间。

如果用户已经提供同一尺度的假设目标，可加 `--targets targets.csv`，表头相同，
只需列出要比较的蛋白。输出 `out/levers.json` 包含各蛋白敏感度、单项变化及
全部目标同时达到时的分数；不把年龄或性别作为目标，不把蛋白当成已证实治疗靶点。

输出包括 `out/report.md`、`out/result.json` 和 `out/levers.json`。
报告以论文卡片开头，保留暂定状态；不把线性评分叫作“线粒体年龄（岁）”、
耗氧量实测值、正常/异常判定、寿命、治疗反应或人群百分位。不要自行修正负分。
每份报告必须保留：

> 边界：本评分仍在验证，只描述公开模型中的线性关系，不代表线粒体年龄、疾病诊断、寿命或干预效果；不能据此开始或停止药物。

方法合同与验证缺口见 `references/contract.md`；研究设计、证据及材料审计见
`references/claims.md`；出处与文件校验值见 `references/sources.md`。
