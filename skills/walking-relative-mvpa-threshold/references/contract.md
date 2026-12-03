# 产品合同

1. 用户提供本人在室内、自选通常速度的改良六分钟步行测试中，经研究相同方法处理的净活动能耗率PAEE，单位J/kg/min；年龄、性别仅作可选上下文。
2. 技能运行时不联网；使用正文印出的绝对切点142 J/kg/min及固定队列步行均值187 J/kg/min，不索取人群原始数据。
3. 报告只输出个人相对MVPA切点及固定绝对切点，不从原始传感器、距离或心率推算PAEE，不计算活动段、运动时长或预测功能衰退。

流水线请求已授权按此范围实施，不另设人工确认关卡。

## 可行性及常数

Hyvärinen 等，2026，The Journals of Gerontology: Series A 81(10), glag219，Methods / Exposure：

- 绝对MVPA切点为142 J/kg/min，是高于基础代谢的2 MET净PAEE；正文对应总强度3 MET（10.5 mL/kg/min）。
- 相对切点 = walk-test-derived PAEE × 142 / 187。
- 187 J/kg/min是本文步行PAEE均值，只作固定缩放锚点，不用个人数值或其他队列均值替换。
- 输入kJ/kg/min乘1000是SI单位换算，不是生理模型参数。没有在MET与J之间自行推导换算。

必要参数全部在正文，无拟合、反推或记忆补常数。输入0.001–3000 J/kg/min是宽松的防误填工程范围，不是论文阈值、健康区间或适用性验证。

## 复现范围

先写 `tests/test_manifest.py::test_printed_normalization_anchor`，检查正文的均值187映射到绝对切点142 J/kg/min；浮点容差1e-12。以下是Exposure原文中的缩放说明：

> To ensure comparability between the absolute and relative definitions of MVPAEE, the walk-test-derived PAEE values were scaled so that their mean corresponded to the absolute moderate-intensity cut-point.

正文另外明确印有“equivalent to a PAEE of 142 J/kg/min”和“mean walk-test-derived PAEE (187 J/kg/min)”。这个锚点只是归一化定义的代数一致性，不是独立个人算例，因此validation=draft、inputs_status=draft。期望数142来自论文，不来自脚本输出。单位测试中的0.187仅是同一输入用kJ表达。

全文Tables 1–4及补充eTables 1–3、eFigures 1–3均无个体PAEE及对应切点的成对算例。eFigure 3提供重分配预测和组成中心，正文给出重分配2 kJ/kg/day对应6米/−3米的例子，但这是另一个回归分析，不属于本产品。不能把其回归系数当成个人可直接套用的米数；本技能未声称重现该例子，也未反推系数。受限的AGNES数据目录没有发布个体文件。相对阈值计算本身不依赖这些个体数据。

## 不实现的部分

- 原始加速度和心电到PAEE：本文引用既往校准、分支方程及商业心电算法；本产品输入已处理PAEE，不补写这些算法。
- 活动段：80%时间超过切点的定义不构成本产品的活动段识别算法。
- 个人未来6MWD/FTSTS：本文不是可直接部署的个体预后模型，本技能没有完整回归截距、协变量参数和预测尺度合同。
- 健康目标：切点是标定数值，不是风险或生物年龄；不提供targets/levers。

## 集成依赖

新增 `schema/units.json` 的 `j/kg/min` 和 `kj/kg/min`（同维度，因子1和1000）是清单检查所需的基础单位登记。打包时必须连同技能与registry一起包含此文件；仅复制技能目录而不更新主仓库单位表，`lsk check`会拒绝未登记单位。没有改动其他技能。
