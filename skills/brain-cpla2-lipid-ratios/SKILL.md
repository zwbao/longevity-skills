---
name: brain-cpla2-lipid-ratios
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes six cPLA2-related lipid ratios from laboratory-normalised LC-MS/MS signals in
  a single human postmortem dorsolateral prefrontal cortex sample. Use when a researcher has an
  already normalised brain lipid panel and wants EPA/AA, DHA/AA, DPA/AA, TXB2/AA, LTB4/AA and LXA4/AA.
  Requires tissue-weight and internal-standard normalisation; blood tests and dietary fatty-acid
  records cannot substitute.
---

# 尸检脑组织 cPLA2 相关脂质比值

输入是同一供者、同一样本的七项实验室归一化信号。这是专门的尸检脑组织脂质组读出，普通体检数据无法运行。

```bash
python3 scripts/personal_report.py --lipids lipids.csv --specimen postmortem-dlpfc --normalization tissue-weight-and-internal-standard --out out
```

先从实验报告确认样本是尸检背外侧前额叶皮层（DLPFC），且峰面积已按组织重量和各自氘代内标归一化；只有确认后才填写这两个参数。无法确认时让脚本输出缺项说明，不能默认勾选。`--age`、`--sex` 可作上下文传入，不影响比值。

CSV 表头为 `marker,value,unit`，每项一行，七个键为 `aa_normalized_score`、`epa_normalized_score`、`dha_normalized_score`、`dpa_normalized_score`、`txb2_normalized_score`、`ltb4_normalized_score`、`lxa4_normalized_score`；也支持清单中的中英文名称。
单位列必须明确填写 `score`，这是已归一化信号的接口标记，不是认知分数或浓度。禁止将浓度值直接改标为 score。七项必须采用同一实验室处理和导出尺度，不能各自缩放成均值 1。

不接收原始色谱文件、未归一化峰面积、对数值、z 分数、血清或红细胞脂肪酸。缺项、未检出、零值、负值或单位不对时，退出 3 并写出 `out/problems.json`，不填补、不输出比值。未知项目也须核对。

成功时写出 `out/report.md` 和 `out/result.json`。报告先放论文卡片，再给六个无量纲比值和输入核对；保留 draft 状态。比值定义见正文 Methods 与 Supplemental Methods S1；可行性和复现缺口见 [计算合同](references/contract.md)，全材料审计见 [来源核查](references/claims.md)。

不要向用户索要论文、补充材料、MSigDB 或 ROSMAP 数据。运行无需联网。不重建 AA meta / AA compass、不预测认知、不输出临床分档。尸检样本没有可供本人实施的目标情景，因此不提供 --targets。

每份报告（含失败报告）必须原样保留：

> 边界: 本报告仅描述尸检背外侧前额叶皮层样本的归一化脂质信号比值，不是活体脑检测、认知预测或痴呆诊断，不能据此开始或停用药物或补充剂。
