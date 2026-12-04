---
name: la-remodeling-apoe-ventricular-change
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. 用三次超声左房内径、实际检查间隔和已有APOE
  ε4携带状态，计算左房变化率及相对同组平均左房变化率的侧脑室年变化关联差。用户询问左房重塑与脑影像的关联、并有连续超声记录时使用；输出研究标准差/年，不输出脑龄、痴呆风险或个人脑室体积预测。
---

# 左房重塑与脑室年变化关联差

用户命令：

> 用我三次心脏超声的左房内径、检查日期和已有APOE报告，计算左房变化率对应的脑室年变化关联差。

读取用户已有的三次可比M型超声左房前后径及检查日期。只有两次、单位不明或APOE状态未知时，指出缺项，不用默认值补齐。不得把左房体积、LAVI或不同切面的长度替代为左房前后径。该技能不建议为了计算而新增基因检测。

把第二、第三次日期距首次的天数各除以365.25，形成实际间隔年数；不假设两段等长。三次内径与两个时间间隔写入同一CSV：

```csv
marker,value,unit
la_first_cm,3.4,cm
la_second_cm,3.5,cm
la_third_cm,3.7,cm
second_elapsed_years,3,a
third_elapsed_years,7,a
apoe4_carrier,0,1
```

这是合成的格式演示，不是论文病例。`apoe4_carrier`只接受0或1：已有基因报告中无ε4为0，至少一个ε4为1，ε4/ε4也填1。内径接受cm或mm并声明单位。中文别名及范围见`skill.json`。范围仅用于查错，不是正常值或适用性阈值。`--age`和`--sex`可选，仅作背景，不参与同组固定协变量的差值计算。

```bash
python3 scripts/personal_report.py --measurements measurements.csv --out out
```

读取`out/report.md`和`out/result.json`。退出码3时读取`out/problems.json`，说明缺项或输入错误，不展示旧结果。错误报告也含论文卡片和边界。

只用预设的主随机截距模型，不按结果选择模型。输出基于三次OLS轨迹与表1B总体均值的差，再应用补表S1中对应APOE组的系数。负值不代表脑室缩小；置信区间不是个人预测区间。此处是回顾性关联解释，不提供`--targets`：左房扩大速度与APOE状态不是本方法验证过的干预目标。

公开材料由技能维护者核查并冻结为有出处的常数。禁止要求用户提供论文PDF、补表、Data S1/S2、dbGaP队列或作者本地结果文件。未取得Data S1/S2，不能宣称已验证区域筛查或图2A原单位换算。参见[合同](references/contract.md)、[证据核对](references/claims.md)、[来源清单](references/sources.md)。

每份报告先展示论文卡片，随后解释与同APOE组、平均左房变化率情境的标准化对比。保留“预印本，未经同行评审”，并原样保留：

> 边界: 预印本，未经同行评审；这是观察性队列关联的标准化对比，不是个人脑室扩大速度、脑龄或痴呆风险预测。负值不能解释为脑室缩小或APOE ε4有保护作用，不能据此设定左房增大目标、开始或停止药物。
