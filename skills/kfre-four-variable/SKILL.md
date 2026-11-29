---
name: kfre-four-variable
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Uses the four-variable Kidney Failure Risk Equation (KFRE) to estimate two- and
  five-year risk of dialysis or kidney transplantation from age, sex, eGFR and urine
  albumin-to-creatinine ratio in adults with established CKD G3–G5. Selects the original North
  American or recalibrated non-North American equation. Triggers on KFRE, 肾衰竭风险, 慢性肾病进展风险, or dialysis
  risk; supports target-value scenarios without interpreting them as treatment effects.
---

# 四变量肾衰竭风险方程

使用 Tangri 等发表于 JAMA（2016）的四变量 KFRE；只计算 2 年和 5 年透析或肾移植风险。

用户命令：**“用我的年龄、性别、eGFR 和尿白蛋白/肌酐比算肾衰竭风险，并比较我给出的目标化验值。”**

## 适用性与输入

先从已有病历核对，再补问缺项，不能猜测：

- 成人，已有 CKD G3–G5 诊断，尚未接受透析或肾移植；不能凭一次低 eGFR 确诊。
- 年龄、论文编码所需性别（男或女）。
- eGFR 的单位为 mL/min/1.73m²，严格小于 60，方法为 CKD-EPI 2009 肌酐方程。若只有其他版本或方法未知，本实现停止，不将其等同于原研究输入。
- 正的尿白蛋白/肌酐比（UACR）：mg/g，或 mg/mmol 乘 8.84。尿白蛋白浓度、总蛋白/肌酐比、试纸分档和“低于检出限”都不能代入。
- 适用医疗地区：北美 `north-america` 用原始方程；非北美 `non-north-america` 用地区校准版本。不按语言或族裔推断；中国属于非北美，但不等于经过单独中国校准。

化验 CSV 使用 `item,value,unit`；中英文名称和单位换算由 `skill.json` 和 skillkit 处理。
不向用户索要论文、补充表、队列数据或代码。常数已冻结在 `scripts/presets.py`。

## 执行

运行 `scripts/personal_report.py`，传入 `--measurements`、`--age`、`--sex`、`--region`、
`--eligible yes`、`--egfr-method ckd-epi-2009` 和 `--out`。仅在上述适用条件已确认时传入确认参数。
可选 `--targets`，表头同化验表，只接受 eGFR 与 UACR 的部分或全部目标值；年龄、性别、地区固定。
不得替用户设定目标，不把模型敏感度当作因果效应。

成功写出 `report.md`、`result.json`、`levers.json`。缺项、错误单位、超范围、未知地区、
不适用人群或无效情景均退出 3，写 `problems.json` 和带论文卡片的中文问题报告；清除旧计算结果。

## 阅读报告

报告从论文卡片开始，列出采用的地区版本、风险时间窗和标准化后的输入。
这是未显式建模死亡竞争风险的 Cox 估计；不输出诊断、转诊阈值、寿命或透析启动日期。
未复现论文的个人绝对风险示例；Table 2 的相对危险度检查不能代替这一验证。
不把群体 C 统计量、Brier score 或平均风险当作这个人的结果。
本实现没有计算六变量、八变量、pooled 方程或北美再校准版本。

每份成功或失败报告必须原样保留：

> 边界: 本报告是成人已确诊 CKD G3–G5、尚未透析或肾移植者的模型估计；不诊断慢性肾病，不预测寿命或开始透析的时间，不能据此开始或停止用药。

来源、可行性及验证缺口见 `references/contract.md`、`references/sources.md` 和 `references/claims.md`。
