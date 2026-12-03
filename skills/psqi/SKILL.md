---
name: psqi
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Scores a completed Pittsburgh Sleep Quality Index (PSQI) questionnaire for the
  past month, producing seven component scores, a global score, and the published screening threshold.
  Use when someone asks to score PSQI or summarize their monthly self-reported sleep quality.
---

# 匹兹堡睡眠质量指数（PSQI）

将用户已完成的、过去一个月的PSQI答卷转为 `marker,value,unit` CSV，再执行：

```bash
python3 scripts/personal_report.py --measurements answers.csv --out out
```

输入清单、题号、别名、单位和编码见 `skill.json`。`--age`、`--sex` 可选，仅作背景。输出 `out/report.md` 和 `out/result.json`；缺项、错单位、非法编码或时间矛盾时退出3，写 `out/problems.json`，不保留旧结果。

- 用户只提供自己的答卷。不要向用户索要论文、附录、数据库或代码。
- 使用正式问卷或经授权的译本作答：[作者官网](https://www.sleep.pitt.edu/psqi)。本技能的中文字段用于答案录入说明，不是新译或改编的量表，不分发问卷原件。
- 所有答案须来自同一过去一个月的通常睡眠情况；不要用昨晚记录、手环记录或家属观察替代。
- Q1/Q3按午夜后小数小时录入：22:30为22.5，06:00为6。不要把HH.MM当小数小时；午夜用0。跨午夜自动计算，在床间隔须大于0且小于24小时。
- Q2填分钟，Q4填实际睡眠小时，不是在床小时。数值可以有小数。时长别名需带单位。
- Q5a–j、Q7、Q8填已作答问卷的频率编码0–3；Q6/Q9填对应的严重程度编码0–3，不直接填每周次数。所有计分项都必填；未知不能填0。
- `q5j_comment_present` 填0或1，表示其他原因说明是否已填写；无需上传自由文本。该值为0时按作者2005年规则将Q5j有效分设为0，但Q5j频率行仍须明确填写。
- Q10及同床者/室友观察不计入总分；不要把这些题目作为额外分数加入。
- 使用作者官方计分说明的明确端点，详见 `references/contract.md`。不混用其他版本的题号、界值或简版B-PSQI。
- 本量表是描述性筛查计分，不是可据此求治疗目标的风险方程；不提供 `--targets` 或药物减量模拟。

报告先放论文卡片，再给七分量、总分、在床时间及自报效率。只说明是否超过5分，不写成失眠诊断或个人敏感度。保留版本说明和下列原句：

边界: 本报告仅反映过去一个月自报的睡眠质量；不能诊断或排除失眠、睡眠呼吸暂停或精神疾病，不能推算寿命或治疗收益，也不能据此开始或停用药物。
