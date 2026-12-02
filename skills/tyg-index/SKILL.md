---
name: tyg-index
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the literal printed TyG formula from fasting glucose and triglycerides when a
  person asks about TyG or brings fasting laboratory results. Explains the unresolved formula/cutoff
  discrepancy and withholds insulin-resistance categories. Optional target inputs show mathematical
  scenarios only.
---

# TyG 指数

用户命令：**“用我的空腹血糖和甘油三酯计算 TyG，说明这篇原始论文能支持什么。”**

使用 Simental-Mendía 等 2008 年原始人体横断面研究。当前只按印出的公式计算；尚无可复现的个人算例，不使用论文切点分档。

收集同次采血的空腹血糖、甘油三酯及明确单位，并确认采样时年龄、采血前实际空腹小时数。原研究为 18–65 岁、空腹 10–12 小时的墨西哥表面健康成人；有妊娠、已知糖尿病、肾病、恶性肿瘤等情况时，不将本方法作为该人群的临床评估。不要建议延长禁食以满足程序。性别不进入公式。

```bash
python3 scripts/personal_report.py --measurements labs.csv --age 40 --fasting-hours 12 --out out
```

`labs.csv` 使用 `marker,value,unit` 三列。支持 mg/dL、mmol/L 和 mg/L，以及清单中的中英文别名。年龄和空腹小时数是用户实际信息，上面命令中的数值只是调用示意。

用户明确给出情景化验值时，可加 `--targets targets.csv`（同样三列，允许只给一项）；不要自行制定目标。输出 `report.md`、`result.json`、`levers.json`。缺项、单位错误或不符合范围时退出 3，读取 `problems.json` 告知缺什么；不要代填或忽略错误。

报告开头保留论文卡片。不得将数值与 4.65 比较、换用另一括号版本、报告个人患病概率或推断治疗效果。情景变化只是数学变化。

禁止向用户索取论文、补充表、队列数据或代码；方法来源已在 `references/` 记录。未取得的附件不能声称已核实。

每份报告原样保留：

> 边界: 本报告仅按原文印出的公式计算数值；公式与切点量级不一致，不能据此判定胰岛素抵抗、估计患病概率或预测寿命，也不能据此开始或停止用药。
