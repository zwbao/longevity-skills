# 证据核查

Simental-Mendía 等，2008，Metabolic Syndrome and Related Disorders，6(4):299–304。
[DOI](https://doi.org/10.1089/met.2008.0034)；全文来源及访问限制见 [contract.md](contract.md)。

研究设计：墨西哥 Durango 人群横断面研究，两阶段随机整群抽样；
Europe PMC / PubMed 标为 Journal Article、Research Support, Non-U.S. Gov't，非综述，非干预试验。
人群招募于 2003–2007 年，无独立外部验证组。

全部样本：筛查 911 人，排除 163 人，分析 748 人（女性 448、男性 300），年龄范围 18–65 岁。
Table 2 的正常糖耐量、IFG、IGT、IFG+IGT 四组分别为 474、145、54、75 人；
其中 HOMA-IR 定义的胰岛素抵抗分别为 67、82、37、55 人，合计 241 人，非抵抗合计 507 人。
这些是同一横断面样本的分组，不是训练集与验证集。
摘要及方法的入选措辞看似只包含糖调节异常，但 Table 2 和讨论明确包含正常糖耐量组；报告按完整结果描述。

物种：人（human；Homo sapiens 为规范学名，原文称 subjects / men / women）。
本文自身没有动物或细胞实验；讨论引述动物研究不作为本文物种。

利益冲突：六页正文未见独立 Competing interests / Disclosures 声明，不能写成“声明无冲突”。
Acknowledgments 写明 Mexican Social Security Institute Foundation, Civil Association 部分资助；未见与工具相关的专利或雇佣声明。

| 论文声称或印出什么 | 补充表实际有什么 | 公开代码实际算什么 | 同名或后续方法的区别 |
| --- | --- | --- | --- |
| p.300 Definitions 印出括号内除以 2 的自然对数公式，两项均为 mg/dL | 正文及可访问文章页未列补充材料；Europe PMC hasSuppl=N | 未列公开代码或个体数据，无法核对原始 SPSS 计算 | 对数外除以 2 不是同一函数，不能凭表格尺度擅自替换 |
| Table 1 列女性、男性及 p 值；行含空腹血糖、TG、TyG 等均值和标准差 | 无附表被用作计算常数 | 本实现只按 Definitions 计算连续值 | 群体均值不能拼成个人输入输出算例 |
| Table 2 以四种糖代谢状态分列，再分有无 HOMA-IR 抵抗；行含年龄、腰围、BMI、血压、血糖、胰岛素、TG、HDL-C、HOMA-IR、TyG | 无释放的个体数据链接 | 不使用其组均值作个体参照分位 | 部分表格单元格有明显尺度疑点；不自行调换或修正后用作计算 |
| Figure 1 标注切点 4.65、敏感度 84.0%、特异度 45.0% | 未列额外 ROC 数据 | 本实现不应用切点，不复算群体性能 | 对照为 HOMA-IR，非钳夹金标准；不能移植后续研究切点 |

验证结论：公式所需运算常数已印出，但没有可复现个人算例；公式与表图尺度未核准。
保持 A 类 draft，仅连续指数，不把现有软件测试或表格抄录标为 reproduced。
