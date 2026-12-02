---
name: nfl-oldest-old-survival-lookup
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Matches plasma neurofilament light (NfL) to the printed oldest-old cohort survival
  probabilities and restricted mean survival times in Extended Data Table 8 of Lorenz et al. (2026).
  Use for an age-appropriate cohort reference lookup with Simoa plasma NfL at an exact printed
  concentration. Holds age, sex and ADL at cohort means; rejects unprinted points and never estimates
  individual remaining lifespan.
---

# 高龄队列血浆 NfL 生存查表

使用 Lorenz 等发表于 medRxiv（2026）的扩展数据表8。预印本，未经同行评审。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 101 --cohort dutch_centenarians --horizon 3 --out out
```

测量表为 `item,value,unit` 三列，例如 `NfL,100,pg/mL`。用户提供真实的 **Simoa血浆** 神经丝轻链浓度、年龄，并明确选择研究参照队列和从采血起的时间窗口。`ng/L` 等于 `pg/mL`，`ng/mL` 乘以1000；由skillkit读取别名、单位及范围。不得把血清、脑脊液或其他平台结果当成相同测量。不要建议为了运行本技能而自行检测。

| 参照队列参数 | 研究背景 | 可选窗口（年） | 已印出浓度（pg/mL） |
|---|---|---|---|
| `dutch_centenarians` | 荷兰入组时自报认知健康百岁老人 | 1、2、3 | 11.9、25、50、50.5、100、200、378.6 |
| `danish_centenarians` | 丹麦1915 West百岁人群队列 | 1、2、3 | 22、25、49.3、50、100、200、460.9 |
| `danish_nonagenarians` | 丹麦1905九十多岁人群队列 | 2、4、6 | 13.9、25、34.1、50、71.4、100、200、384.7 |

年龄须在研究总体92–107岁内，百岁参照须≥100岁，九十多岁参照须<100岁。这只是使用范围检查，不证明个体可获得同等预测准确性。不要根据国籍或单次认知量表分数自动挑选队列；不清楚研究背景是否合适时，先明确这是哪个队列的参照。可选`--sex male/female`仅记背景。年龄、性别、ADL均不用于重新计算预测值；表8的协变量始终固定在队列均值。

浓度必须精确命中表格点，其他浓度如75 pg/mL返回输入问题，不能把真实测量改为50或100。没有连续曲线或个体化校准系数，不插值、不取整、不外推。

可用`--targets targets.csv`比较用户指定的另一个已印出浓度，表头同测量表。`levers.json`列相邻印出点的差异和指定情景差异；间隔不等，没有连续导数，也不代表NfL可主动改变或降低后会延寿。年龄、性别、队列和时间窗口不能作为目标改变。

成功输出`report.md`、`result.json`、`levers.json`。缺项、错单位、越界或未印出的输入退出3，输出`problems.json`、所有数值为空的`result.json`和中文说明，清除旧结果。论文卡片位于每份报告开头。

内置表8数值，运行不联网。禁止要求用户寻找论文、补充材料、模型系数、代码或研究个体数据。

报告必须说明RMST是指定窗口内的研究模型平均生存时间，置信区间属于研究模型；0.0%为舍入值。相对中位数的月差直接保留原表数字，不由已舍入的年数重算。必须原样保留：

边界: 这是预印本在年龄、性别和日常活动能力固定为队列均值时的查表值，不是个人剩余寿命预测，也不是阿尔茨海默病诊断；未在中国人群或其他检测平台校准，不能据此决定治疗、开始或停用药物。浓度情景差异不代表降低 NfL 后的因果获益。

详见[合同](references/contract.md)与[证据核查](references/claims.md)。
