---
name: lumbar-age-selta
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example. Computes lumbar Age Delta and Age Selta from the person's existing segment age
  predictions produced by the method of Luo et al. (2026). Use for 腰椎影像年龄差、 Age Selta or 分节段退变影像界限
  when same-examination L1–L3, L3–L4, L4–L5 and L5–S1 predicted ages are available. Preserves signed
  differences and explains conflicting threshold wording. Requires a confirmed usable L1–L3 baseline.
  Does not infer ages from raw MRI or estimate clinical symptom probabilities.
---

# 腰椎 Age Selta

用户命令：“用我这次腰椎检查的分节段预测年龄计算 Age Delta 和 Age Selta，并解释论文界限。”

输入是**本文估龄方法已经生成的四个预测年龄**，不是原始影像或普通放射报告。
需要同一次检查的 L1–L3、L3–L4、L4–L5、L5–S1 预测年龄（岁）、检查时实足年龄，
以及原报告或专业评估对 L1–L3 能否作为基线的确认。不能用其他时钟、其他 MRI
模型、Pfirrmann 分级或实足年龄替代这些预测值。缺项时告诉用户缺少哪一项，不代填。

CSV/TSV 表头为 `marker,value,unit`，用 `L1-L3 predicted age` 等行名或
`l1_l3_predicted_age_years` 等清单键名；单位 `a`、`years`、`岁` 等均表示年。
运行：

```bash
python3 scripts/personal_report.py --measurements /path/to/segment_ages.csv --age 54 --baseline-status normal --out out
```

`--age` 填本人的检查时年龄；示例中的 54 来自论文图 6a，不是默认值。
只有已有依据确认 L1–L3 可作基线，才使用 `--baseline-status normal`。
异常填 `abnormal`、不清楚填 `unknown`，两者都会停止计算；不让助手从 Age Delta
大小自动判断是否正常。`--sex` 可选，不影响计算。

成功时写中文 `out/report.md` 和 `out/result.json`。缺项、错单位、非数值、
超出输入防错范围或基线未确认时退出 3，写 `out/problems.json`，所有结果置空。
范围是防错规则，研究适用范围另在报告中提示。

结果保留：基线预测年龄减实足年龄（Age Delta）、各易退变节段减基线的有符号
Age Selta、其绝对值和阈值对照。正差超过 3 年标记论文探索性界限；绝对差不超过
3 年仅表示未超过界限。负差的绝对值超过 3 年时明确显示原文解释冲突，不作风险归类。

不接受目标值文件：模型预测年龄不是可直接设定的生活方式指标，差值也没有干预效应模型。
不要给出疼痛概率、治疗分层、药物剂量或复查周期。数值复现不等于临床效能得到验证。

技能已核对公开全文、图表及源代码；不要向用户索要论文、补充表、训练集或模型权重。
不下载或运行上游 MRI 推理，不向网络发送个人数据。

每份报告以论文卡片开始，必须原样保留：

> 边界: 本报告仅对本文方法已生成的腰椎分节段预测年龄计算差值，并对照探索性影像界限；不从原始 MRI 估龄，不诊断椎间盘退变，不预测腰痛、神经症状或个人发病概率，不据此决定治疗、手术或复查间隔，不能据此开始或停用药物。

来源、可行性和符号差异见 [合同](references/contract.md) 与 [核查记录](references/claims.md)。
