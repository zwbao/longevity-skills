---
name: advanced-ckm-relative-odds
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes advanced cardiovascular-kidney-metabolic (CKM stages 3–4) relative odds from
  age, sex, BMI, marital status, education, smoking and drinking, using one of three Chinese cohort
  main-effect models. Use when a person asks to compare CKM-related profiles or explicit BMI and
  lifestyle scenarios. Requires an explicit reference age and BMI; reports associations only.
---

# 晚期CKM相对优势比

用户命令：

> 用我的年龄、性别、BMI和生活史，按所选中国队列比较晚期心肾代谢综合征的相对优势比；说明参照人，有目标时比较情景。

读取 `references/contract.md`，依据 `skill.json` 收集资料，运行
`scripts/personal_report.py`。所需系数已冻结在 `scripts/presets.py`，原始表格单元格在
`references/table-s5.md`。不要向用户要论文、补表、原始队列数据或代码仓库。

## 选择模型与参照

必须指定 `--cohort chns|charls|clhls`，分别对应 CHNS 2009（≥30岁）、
CHARLS 2011（≥45岁）、CLHLS 2012（≥65岁）。这是三个不同的关联模型，
不平均系数，不按计算结果挑队列，也不在年龄变化时自动换队列。

`--reference-age` 与 `--reference-bmi` 必须明确指定。参照的其他类别固定为
S5 的 Female、Married、>=primary high school、Non-smoking、Drink No。
这不是“正常人”或“健康人”；参照年龄和BMI不是推荐值。

## 输入和执行

`--measurements` 为 CSV/TSV，列名 `marker,value,unit`，必须有：

| marker | 内容 | 单位 |
| --- | --- | --- |
| bmi_kg_m2（可用BMI） | 本人体重指数 | kg/m2 |
| not_married | 0=Married；1=Not married | 1 |
| education_code | 0=原文 >=primary high school；1=Illiterate；2=Primary school | 1 |
| smoking_code | 0=Non-smoking；1=Ever Smoking / Ex-smoker；2=Smoking | 1 |
| drinking | 0=No；1=Yes | 1 |

年龄用 `--age`（岁），性别用 `--sex female|male`（也接受女/男）。
教育最高组的英文标签含混，保留原文，不从教育年限自行推断。
吸烟和饮酒的量、频次、戒除时长没有定义，不凭空设阈值；不能明确对应调查
类别时，应补充信息，不能将未知填0。程序只接受明确编码。

以下是合成资料的执行示范，不是论文个人示例或目标建议：

```bash
python3 skills/advanced-ckm-relative-odds/scripts/personal_report.py \
  --measurements my_ckm.csv --age 70 --sex male --cohort charls \
  --reference-age 70 --reference-bmi 25 --out out
```

`--targets targets.csv` 使用相同表头，只接受 BMI、吸烟类别和饮酒类别的部分行。
目标表不接受年龄、性别、教育、婚姻或参照参数。不替用户设目标，不把类别
对比解释为干预效果，尤其不能建议开始饮酒。

成功写 `out/report.md`、`out/result.json` 和 `out/levers.json`。
缺项、错误单位、超范围、类别小数、未知字段或读表失败时退出3，写
`out/problems.json`；报告先放论文卡片，再说明本次没有计算。禁止默默补项。

## 报告边界

只报告相对明确参照人的优势比、自然对数、逐项倍数和目标情景差异。
不报告绝对患病概率、个人CKM分期、联合置信区间、未来进展或预期寿命。
S6交互项不能与S5系数拼接。验证仍为暂定：单项参数核对并非完整个人读出的
独立复现。原文OR只有两位小数，较大的年龄或BMI差可能放大舍入误差。

每份报告保留：

> 边界：这是中国成人横断面关联模型的相对优势比，不是个人患病概率、CKM分期、未来进展预测或干预疗效；不能据此开始或停止药物，也不能把饮酒相关OR解读为饮酒建议。
