---
name: mmse19-cognitive-trajectories
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Classifies three chronological SABE 19-point abbreviated MMSE assessments into stable,
  worsening, improving, or fluctuating cognitive screening trajectories. Use when a person asks how
  their repeated abbreviated MMSE results have changed. Requires confirmation of the 13-item, 19-point
  instrument; standard 30-point MMSE scores cannot be substituted. Reports screening categories, not
  dementia diagnosis or personal mortality probabilities.
---

# 19分简版MMSE认知轨迹

适用于有三次同一版本简版MMSE记录、测量时均存活的老年人。先核对量表确为论文使用的13条目、满分19分简版，并按实际日期从早到晚排列。只有30分版、量表版本不明、少一次测量、失访或死亡记录时，不能套用；不要把缺测记成0分。

## 用户命令

“请按时间顺序，用我三次19分简版MMSE结果描述认知轨迹。”

## 执行

测量表列为 `marker,value,unit`，行名为 `mmse19_first_score`、`mmse19_second_score`、`mmse19_third_score`。填原始整数总分，单位为 `1`。这是量表得分，没有30分版到19分版的换算。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --scale-max 19 --out out
```

`--scale-max 19` 仅在核对三次量表版本后填写，不能由总分不超过19来推断。可选 `--age` 为首次测量年龄，`--sex` 为性别；二者只作背景，不改变分类。无需目标文件；这是历史测量分类，不是可通过调整输入推算收益的风险模型。

脚本完全离线。不要向用户索取论文PDF、补充表、研究队列、Sankey图或模型系数。公开材料已核查，来源与限制见 `references/contract.md`、`references/claims.md`。

输出 `out/report.md` 与 `out/result.json`；缺项、错单位、超范围、非整数或版本未确认时退出3并写 `out/problems.json`。失败报告同样以论文卡片开头，保留边界，不给出分类。

## 解释

按正文切点先判每次筛查状态，再根据三次状态判断稳定、恶化、改善或波动。波动指两次状态改变方向相反；同一状态内分数变化不改变类别。持续达到认知缺损阈值也可被称为“稳定”。

论文研究来自巴西圣保罗社区60岁及以上居民，测量相隔约四年和五年。其他地区、语言版本或时间间隔未由此研究验证。原文“恶化”也包含转入死亡，本技能的完整认知测量范围不涵盖这类路径，不能用其输出复算整队列比例。不能把表2的比值比或图1的群体概率写成个人死亡风险。

验证为暂定：文字分类例子和阈值有测试，但全文没有可复算的个人数值示例，不能声称已经复现个人预测。

每份报告以论文卡片开头，并逐字保留：

> 边界: 仅按论文的19分简版MMSE筛查状态描述三次认知轨迹，不能诊断痴呆、预测个人死亡概率或寿命，也不能据此开始或停止用药；30分版MMSE不可换算后套用。
