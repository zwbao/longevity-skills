---
name: onset-age-cci-contrast
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Uses a person's current age and two first-recorded diagnosis ages to calculate a
  single-phenotype age-adjusted CCI prediction contrast from published onset-age regression
  coefficients. Use when someone asks how their recorded disease onset compares with a specified
  reference onset age in relation to comorbidity burden. Supports the phecodes printed in
  Supplementary Table 2; reports in Chinese.
---

# 首次诊断年龄与共病负担对照

当用户已有某疾病的首次诊断记录，想比较自己与一个明确参照首次记录年龄时使用。
同一疾病、同一当前年龄、同一性别，只变更模型中的首次记录年龄。
报告的是年龄校正 CCI 的预测差值；此技能不计算衰老时钟或绝对风险。

## 一条命令

```bash
python3 scripts/personal_report.py --measurements history.csv --age 60 --phecode 401.1 --out out
```

`history.csv` 示例（合成输入，用于演示文件格式，不是论文案例）：

```csv
marker,value,unit
onset_age_years,40,a
reference_onset_age_years,50,a
```

- `--age` 为当前实足年龄（岁）。本接口限成年人18–110岁，仅为输入合理性检查，非论文验证范围。
- 两个首次记录年龄均以岁（`a`）提供，也接受月（`mo`，除以12），须大于0且不超过当前年龄。
- 首次记录年龄是EHR中最早的该表型记录年龄，不自动等于生物学发病时间；未知或未患病不得填0。
- `--phecode` 是补表2所列的表型编码字符串，完整支持清单在 `data/table2.tsv`。
  原发性高血压 `401.1` 已与正文核对。ICD-9、ICD-10与phecode不是同一编码；
  不能凭相似数字转换。无可靠映射时说明缺少表型确认，不猜编码。
- 参照年龄必须由用户明确提供或确认其含义，不设健康标准或“正常发病年龄”默认值。
- `--sex female|male|unknown` 可省略；两边性别相同，性别项抵消。

## 输出与限制

成功写入 `out/report.md` 和 `out/result.json`。输入缺失或无效时退出3，写入
`out/problems.json` 及带论文卡片的中文报告，不保留旧的计算结果。

报告顺序为论文卡片、个人对照、解释、计算依据、边界。保留暂定状态和来源。
不能把差值解读为已患病程度、未来死亡概率、延缓发病的因果效应或实际CCI。
多个phecode是分别拟合的模型，不能累加。当前年龄交互项可能改变差值的方向，
不得把负的首次记录年龄主效应直接解释为所有年龄下均有同方向关联。

既往首次诊断年龄不是可改变目标，因此不提供 `--targets` 或干预杠杆输出。
无需向用户索取论文、补表、eMERGE数据、UW数据、作者中间CSV或训练权重；
计算所需公开系数已冻结在本技能。不得重新训练模型或补造截距。

每份报告必须保留：

> 边界: 这是观察性回归模型在同一当前年龄、同一性别下的关联差值，不是你的实际CCI、生物年龄、死亡概率或干预效果；首次记录年龄受就医和记录完整性影响。既往首次诊断年龄不能作为可改变的目标，不能把不同疾病的差值相加，不能据此开始或停止任何药物。

来源、提取方式和验证缺口见 `references/contract.md`、`references/claims.md`、
`references/sources.md`。
