---
name: ct-muscle-quality-frailty-alert
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Compares an older adult's existing L3 noncontrast CT skeletal muscle radiodensity (SMD)
  and/or NAMA/TAMA percentage with sex-specific exploratory frailty alert lines. Use for CT muscle
  quality, myosteatosis, 肌肉密度、正常衰减肌肉占比或衰弱预警线对照。
---

# CT 肌肉质量探索性衰弱预警线

适用于至少 65 岁、已有专业影像测量的使用者。依据 Yang 等，GeroScience 2026，DOI 10.1007/s11357-026-02279-8。数据类型为影像定量指标；不处理 DICOM、截图或 PDF，不自行分割影像。

```bash
python3 scripts/personal_report.py --measurements my_ct.csv --age 75 --sex female --out out
```

测量文件为 `item,value,unit` 三列 CSV/TSV。必须确认非增强 CT、L3 单轴位全腹肌群、5 mm 层厚，且提供 SMD 或 NAMA/TAMA 至少一项。示范文件仅说明格式，不是完整论文算例：

```csv
item,value,unit
nama_tama_pct,62.35,%
ct_noncontrast,1,score
ct_level_l3,1,score
ct_slice_thickness_mm,5,mm
```

- SMD 使用 `smd_hu` 或 `SMD`，单位 HU，为 SMA（NAMA＋LAMA）的平均衰减值。
- NAMA/TAMA 使用 `nama_tama_pct` 或 `NAMA/TAMA`，单位 `%`；原始比例可用单位 `1`，按精确系数 100 转成百分数。不得把 NAMA/SMA 或 TAMA/NAMA 当成本指标。
- `ct_noncontrast` 和 `ct_level_l3`：1 表示已经从影像报告确认；0 表示其他或未知，会停止计算。不可为通过检查而猜填。
- `--age` 为岁；`--sex` 支持 female/女、male/男，选择论文同一性别的预警线。
- 条件不符合、缺项、单位错误或范围错误：退出码 3，读取 `out/problems.json` 和中文 `out/report.md`，向用户说明需核实的测量。既往结果文件会清除。

成功后读取 `out/report.md` 与 `out/result.json`。两项分别报告低于、等于或高于线，未提供的项为 null；不合并阳性，不推算 CFS、概率或治疗目标。预警线是本研究 CFS≥6 者的性别分层均值，不是 ROC 最优诊断界值。等号没有作者规定的阳性含义，单列为等于线。`validation` 为 draft：核对常数与软件行为不等于复现个人预警算例。

技能已经冻结所需数值及出处，运行不联网。不得向用户索要论文、补充文档、CARD 原始队列或模型代码。只利用已有 CT；不要求为这个计算新增扫描。不提供 `--targets`：这是一项横断面参考线对照，不是可用来量化干预效果的目标模型。

每份报告先放论文卡片，末尾原样保留：

> 边界: 这是单中心横断面研究的探索性预警线对照，不是衰弱或肌少症诊断、个人患病概率或未来风险预测；高于预警线不能排除衰弱，低于预警线不能证明因果关系，不能据此开始、停止或调整药物。

来源、图表检查记录及限制见 [references/contract.md](references/contract.md) 与 [references/claims.md](references/claims.md)。
