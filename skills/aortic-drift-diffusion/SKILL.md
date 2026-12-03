---
name: aortic-drift-diffusion
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes age-adjusted thoracic aortic morphology deviations from normalized surface
  area and integrated Gaussian-curvature fluctuation using published sex-stratified drift-diffusion
  models. Use for a person's preprocessed aortic imaging measurements and questions about deviation
  from age-specific reference morphology.
---

# 主动脉漂移扩散参考模型

将个人胸主动脉的大小、形状指标换算为同龄参考人群中的 z 值、联合马氏距离平方和统计偏离标记。采用 Twohig 等 medRxiv 2026 第二版；预印本，未经同行评审。

## 用户命令

“请用我的主动脉影像归一化指标、扫描时年龄和性别，计算与同龄参考人群的偏离值。”

## 输入与运行

需要影像处理团队按作者方法提供同一次扫描的两个无量纲指标，以及扫描时年龄（4–99 岁）和模型性别分层。常规体检报告上的最大直径不能替代。仅有原始 CT、DICOM、网格或原始表面积时，说明尚缺合适的形态指标，不猜数。

CSV 或 TSV 表头为 `marker,value,unit`，两项分别为：

| key | 含义 | 单位 | 作者导出列别名 |
| --- | --- | --- | --- |
| aortic_area_ratio | 归一化主动脉表面积 | 1 | SurfaceArea_Norm_mean |
| aortic_curvature_ratio | 归一化积分高斯曲率波动 | 1 | IntGaussian_Fluct_Norm_mean |

单位 `1` 表示无量纲比值。只接受上述规范；百分数、原始曲率、直径、体表面积指数及其他软件的归一化值不能直接代入。处理范围为右冠状动脉至腹腔干，需遵循作者的网格、分区、参考尺度及聚合方法，详见 [产品合同](references/contract.md)。不向用户索要作者队列、PDF、补充表或 GitHub 文件。

在技能目录执行：

```bash
python3 scripts/personal_report.py --measurements /path/to/measurements.csv --age 50 --sex female --out out
```

`--sex` 接受 female/f/女 或 male/m/男。小于 19 岁使用儿童大小模型，19 岁起使用成人模型；形状使用男女共用的全年龄模型。4–99 岁外停止，不外推至婴儿。年龄用小数岁时保留原值。

输出 `out/report.md` 和 `out/result.json`。缺失、错单位、范围不符或不可读输入均退出 3，并生成 `out/problems.json`，交由个人助手说明需要补充或核对的测量。失败重跑会删除旧结果。

## 解释规则

报告开头必须保留论文卡片。z 值说明方向，d² 表示两个坐标的联合偏离；尾概率是参考分布概率，不能称为患病概率。单项范围内不能保证联合范围内，统计越界也不能确诊夹层。不得将结果换算为“主动脉年龄”、未来风险或治疗收益。

预印本状态必须为 draft。验证块保留文中卡方阈值的复现，但不得说完整个人案例已复现。该方法没有可由生活方式目标直接设定的输入，也没有干预模型，因此不生成 targets 或 levers。

每份成功或失败报告原样保留：

> 预印本，未经同行评审；结果仅表示影像形态相对参考人群的统计偏离，不是夹层诊断、未来患病概率或手术指征，不能据此开始或停止药物。

资料核对见 [证据记录](references/claims.md) 与 [产品合同](references/contract.md)。

