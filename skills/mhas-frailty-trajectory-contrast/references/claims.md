# 证据与材料核查

研究设计：Brunetti 等，medRxiv 2026，墨西哥 MHAS 纵向观察队列；不是随机试验。预印本未经同行评审，正文模板中的“externally peer reviewed”不改变 medRxiv 页面标识及本技能 draft 状态。

全部样本组：基线受访 14,154，排除不足 50 岁 1,669，剩余 12,485；再排除所有波次健康缺陷均缺失者 45，分析样本 12,440，其中男 5,698、女 6,742。终末模型限随访死亡的 4,533 人。波次为 2001、2003、2012、2015、2018。多重插补 40 份，完整案例分析为敏感性分析；没有独立外部验证队列，完整案例模型的实际纳入人数未在 S6/S7 单列，不猜测。

物种：人（human / Homo sapiens）；无动物实验。

利益冲突：全文声明无 competing interests。资助为 Wellcome Career Development Award 225868/Z/22/Z 和 MRC LID MR/W006677/1。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或相关方法的区别 |
|---|---|---|---|
| 女性基线 FI 较高且随时间差距扩大 | S6 多重插补及完整案例两组固定效应、SE、95% CI、p-value 和随机效应 | Stata 重新拟合加权混合模型，带年龄、性别、饮酒、认知的时间交互；没有冻结拟合对象 | 本技能为固定效应条件差值，不是独立的临床衰弱诊断量表 |
| FI 使用 31 个缺陷 | S1 列 39 个原始变量，9 个 CES-D 合成 1 个缺陷；有波次可用性和计分 | 清洗脚本处理各波次缺失及变量编码 | 不与仓库 deficit-accumulation-frailty-index 的其他缺陷集合混用 |
| 死亡前 FI 非线性加速 | S7 为独立终末模型，列顺序先完整案例、后多重插补 | `14_MHAS_MI_time-to-death.do` 用死亡前时间 | 本技能不实现，不能要求活着的人填写死亡日期 |
| 女性死亡风险较低 | S5 给 Cox HR、SE、95% CI、p-value | Cox 模型需要原始数据和基线风险才能预测绝对风险 | 不将 HR 或 FI 差值转换为寿命 |

## 已读补充内容与列名

- 补充方法（pp. 2–6）：Objective 1、Objective 2、Handling missing data、Secondary Analysis、Analytical approach。明确随机截距/斜率、三次时间、性别特异协方差及协变量时间交互。
- S1（pp. 7–8）：Deficit、Cut-off、Deficit availability；39 原始项目及 31 个最大缺陷定义。标题的缺失率描述与正文措辞不一致，未用作本技能计算。
- S2（p. 9）：Variable、Type、Categories/Range、Measurement Details；用于输入编码。
- S3（pp. 10–11）：Whole Sample、Men、Women、p-value；加权基线描述，不当作精确中心化参数。
- S4（p. 12）：男女分表，各 Wave 1–5 的 FI mean/SD、median/IQR、range、missing、frailty category；属于实测群体统计，不是完整个人输入的模型示例。
- 图 S1（p. 13）、S2（p. 14）：文本读取获得标题和嵌入图片链接，没有数字化曲线；分别为 FI 分布和 Cox 调整生存曲线，不用于计算常量或测试期望值。
- S5（p. 15）：Predictor (units; base)、HR、SE、95% CI、p-value。
- S6（pp. 16–17）：Longitudinal Model: Multiple imputation / Complete-case analysis；各组 Predictor (units; base)、Coef.、SE、95% CI、p-value。只用多重插补 Coef.，全部主效应与交互列在 `presets.py`；有 Constant，没有精确中心化均值或完整固定效应协方差矩阵。
- S7（pp. 18–19）：Time-to-death Model: Complete case analysis / Multiple imputation；同类系数列，另有随机效应。行标签写 years since baseline，但表注、方法及代码明确 years before death；本技能不使用该模型。

正文的 0.159/0.173、0.281/0.310 为边际预测，缺个人完整输入。正文另称 17 年女性高 27.5%，与所印均值比值并不相符；不复用这一百分数。
正文终末差值及 S7 系数也有末位精度差异；不混用到 S6 模型。
代码来源、访问限制和计算可行性见 [contract.md](contract.md)。
