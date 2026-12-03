---
name: weighted-oneill-spatial-entropy
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Calculates community-size-weighted O’Neill spatial entropy from a person's whole-brain
  community fractions and a complete local contiguous-pair probability matrix. Use when a person has
  processed brain-network statistics and asks for brain-network spatial disorder. Requires
  imaging-derived inputs; does not infer brain age, physical performance, disease or intervention
  effects.
---

# 脑网络加权 O’Neill 空间熵

用户命令：**“用我的脑网络社区和邻域配对概率，计算这个邻域的空间熵。”**

适用输入是本人静息态 fMRI 已经完成影像预处理及社区划分后导出的统计表。
`data_type` 为影像衍生数据，不是常规体检。普通 MRI 文字报告、BMI、年龄或
身体功能评分都不能替代这些概率。原始 NIfTI、DICOM、BOLD 时间序列不能直接运行。

## 输入与运行

每次处理一个人的同一次扫描、一个指定体素的邻域。
CSV 表头为 `marker,value,unit`，`marker` 用竖线连接指标名及社区编号。
社区编号用大小写敏感的英文字母、数字、下划线或短横线，必须在两张概率表中一致。

- `p_a_fraction|A`：社区 A 占全脑所有网络体素的比例。全脑每个实际社区各一行。
- `p_ab_fraction|A|B`：指定邻域内相邻体素的 A、B 配对比例。全脑 M 个社区对应
  完整 M×M 矩阵，每项一行；包含 `A|A`、`A|B`、`B|A` 及显式零值。
- `unit` 必须写 `1`（比例）或 `%`（百分数，乘 0.01）。指标部分也接受
  `全脑社区占比`、`相邻配对比例` 及 manifest 中的其他别名。

全脑比例总和为 1；配对矩阵必须对称，整个矩阵总和为 1。不能逐行归一化，
不能交半个三角矩阵，不能用邻域内社区占比冒充全脑权重。小数校验容差是 1e-8，
不会自动补零、对称化或重新归一化。缺项或格式错误时，按 `out/problems.json`
解释需要重新导出哪项数据。

```bash
python3 scripts/personal_report.py --measurements /path/to/my_neighborhood.csv --out out
```

`--age`、`--sex` 可省略，只作背景，不改变熵值。此读数的输入不是可直接设定的
生活方式目标，因此不提供 `--targets`。结果写入 `out/report.md` 和 `out/result.json`；
输入问题退出 3，写 `out/problems.json`，不留下本次计算结果。

## 数据来源和解释边界

使用论文第 2.7 节式（1），自然对数。所需权重全部来自个人全脑社区比例，
没有人群拟合系数或外部查表。原研究邻域延伸三个体素；公开方法代码用欧氏距离
半径三个体素、面相邻体素配对。输入表的提取方式见 [合同](references/contract.md)。

不要向用户索取论文 PDF、补充材料、B-NET 队列或公开代码。
这些文献材料已核对，见 [来源记录](references/sources.md)。用户只需自己的数据。
论文未公开个人概率及对应数值示例，验证状态保持 draft。不要把图中色标、
队列均值或本脚本的合成测试当成论文复现。

每份报告先显示论文卡片，再显示个人数值。不得判断数值正常或异常，不得声称
同龄人百分位、脑龄或预测身体功能；不得根据 BMI 的人群相关性计算减重收益。
必须原样保留：

**边界: 这是个人脑网络指定邻域的研究性空间熵读数，不是脑龄、疾病诊断、身体功能评分或未来风险；横断面关联不能证明因果，也不能据此预测减重或运动效果，不能据此开始或停止用药。**
