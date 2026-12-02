---
name: ipf-effect-allele-count
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Computes the unweighted IPF effect allele count from a person's complete 17-locus
  risk-allele copy counts, using the published allele definitions. Use for IPF遗传负担、17位点风险等位基因计数 or an
  IPF EAC request. Produces a Chinese report with per-locus inputs and a total, without disease
  probability, lung-function prediction or treatment recommendations.
---

# IPF风险等位基因计数

基于 Campisi 等，npj Aging 12:154（2026），DOI: 10.1038/s41514-026-00434-1。
读取这个人自己的完整17位点风险等位基因拷贝数，按正文EAC定义等权求和。

## 用户命令

```bash
python3 skills/ipf-effect-allele-count/scripts/personal_report.py --measurements my_counts.csv --out out
```

`--age`（岁）、`--sex` 可选，只作上下文，不改变计数。遗传输入不是可改变的干预目标，不提供 `--targets`。

## 准备个人输入

CSV表头为 `marker,value,unit`，每个位点一行，`value` 为该风险等位基因的整数拷贝数（0、1或2），`unit` 为 `1`（无量纲计数）。
`marker` 使用下表输入键，也可用 `skill.json` 中完整的中文或英文拷贝数名称。

| 输入键 | 风险等位基因 | 另一等位基因 |
| --- | --- | --- |
| rs11191865_a_count | A | G |
| rs12610495_g_count | G | A |
| rs1278769_g_count | G | A |
| rs1981997_g_count | G | A |
| rs2034650_a_count | A | G |
| rs2076295_g_count | G | T |
| rs2609255_g_count | G | T |
| rs2736100_a_count | A | C |
| rs35705950_t_count | T | G |
| rs4387287_a_count | A | C |
| rs4727443_c_count | C | A |
| rs5743890_t_count | T | C |
| rs5743894_c_count | C | T |
| rs6793295_c_count | C | T |
| rs7725218_g_count | G | A |
| rs7934606_c_count | C | T |
| rs3893252_t_count | T | C |

等位基因表已按补表6冻结于 `scripts/presets.py`，运行不联网。
从个人检测报告整理计数前，核实rsID、检测链方向与等位基因标记；仅在方向和两个等位基因都明确时数风险字母的拷贝。
脚本不读VCF、芯片原始文件或PDF，不进行基因分型、链方向自动翻转或插补。
VCF的0/1编码表示REF/ALT，不能直接当成风险等位基因编码；ALT也不一定是风险等位基因。
若方向不明、一个位点缺测或无调用，需补充或核实个人检测结果，不可填0、用人群频率插补或按已测位点缩放。

不要向用户索取论文PDF、补表、PGS文件、参考人群、GEO或作者的队列数据；公开方法信息已由技能处理。
用户只需提供自己的检测结果或已核实的计数。

## 输出与边界

成功生成 `out/report.md` 和 `out/result.json`；缺项、错误单位、超范围或小数计数退出3，生成 `out/problems.json` 和中文问题报告，不给总分。
报告开头保留论文卡片；给出17位点输入及EAC总数，不将论文患者的10–22范围或均值16用作个人风险切点。
论文未公开个体基因型与EAC配对示例，验证暂定；工程测试不能替代论文示例复现。
不将另外两套加权PRS的AUC或OR套用到EAC；不输出患病概率、肺功能、生物年龄、寿命、药物剂量或启停建议。
体检结果、年龄、性别及现用药不增删或重加权位点。

每份报告保留：

> 边界: 本报告只按论文指定的17个位点计算等权风险等位基因计数，属于探索性遗传负担读出；不用于诊断、估计个人患病概率、肺功能或寿命，也不能据此开始、停止或调整药物。

材料核查、模型差异及验证缺口见 `references/contract.md`、`references/claims.md` 和 `references/sources.md`。
