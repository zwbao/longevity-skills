# 论文核对记录

研究设计：原创人体前瞻性观察队列，SNAC-K，随访12年；非随机试验、非综述。
全部样本组：瑞典斯德哥尔摩基线3363人，排除1315人，分析2048人；其中非房颤1917人、房颤131人。补充流程图先排除394人至2969人，再因缺测排除921人至2048人；各项排除原因有重叠，不能直接相加。无独立验证队列。
物种：人（human；研究对象为社区居住、60岁及以上成年人）。
利益冲突：正文 Conflict of interest 写 None。资助包括瑞典研究理事会、瑞典卫生与社会事务部、地方政府、Karolinska Institutet、欧盟项目；声明资助方未参与设计、收集、分析解释、写作或发表决定。
作者/年份：Celik 等，GeroScience，2026；出版社在线发表日期2026-06-23，当前页面未列卷期。

## 材料及字段审计

2026-12-04 核对：

- [出版社全文](https://link.springer.com/article/10.1007/s11357-026-02319-3)及[PDF](https://link.springer.com/content/pdf/10.1007/s11357-026-02319-3.pdf)。网页只有一个补充文件链接。
- [Supplementary file1 / 11357_2026_2319_MOESM1_ESM.docx](https://static-content.springer.com/esm/art%3A10.1007%2Fs11357-026-02319-3/MediaObjects/11357_2026_2319_MOESM1_ESM.docx)：下载并读取全部正文、表格、流程图文字和链接关系，无额外外部附件链接。
- [SNAC-K](https://www.snac-k.se/)及[数据申请说明](https://www.snac-k.se/for-researchers/application-form/)：数据需申请审批，不是公开下载文件。论文和附件未提供分析代码仓库或已发布数据链接。
- 本机没有指定订阅缓存，材料临时保存于仓库外；没有复制全文或附件进仓库。

| 材料 | 已核对列名/内容 | 本技能用途 |
|---|---|---|
| Methods / Muscle mass，PDF p3 | sex-specific percentile；男性、女性的 calf circumference 切点 | 唯一分档常数来源 |
| Table 1，PDF p6 | Variables；Overall (N=2048)；Non-AF (N=1917; 93.6%)；AF (N=131; 6.4%)；p value | 样本描述；脚注再次给出小腿围切点 |
| Table 2，PDF p7 | AF；Calf circumference / Chair stand test / Handgrip Strength change per year；β (95% CI)；p-value | 暴露组年度变化差异，不作为个人预测 |
| Tables 3–4，PDF p7 | AF status and GDF-15 / IL-6 marker levels；三种肌肉结局 change per year；β (95% CI)；p value | 人群分组关联，无完整个人模型参数 |
| Figures 1–2，PDF p3、p8 | 基线炎症分布；房颤/炎症分组的预测轨迹 | 无个人小腿围分档算例 |
| Supplementary Figure 1 | 3363→2969→2048 流程与排除原因 | 样本来源审计 |
| Supplementary Tables 1–2 | 房颤/炎症组；Baseline；Year 3；year 6；Year 9；Year 12；calf circumference (cm)、chair stand (sec)、grip strength (kg) | 人群预测值，非本技能个人算例 |
| Supplementary Table 3 | Exposure groups；Calf circumference、Chair stand test、Handgrip strength；β Coef (95% CI)、p-value | 额外调整脑血管病敏感性分析 |
| Supplementary Table 4 | Interactions；三个肌肉结局；β Coef (95% CI)、p-value | 房颤与炎症的交互检验 |
| Supplementary Table 5 | Exposure groups；三个肌肉结局；β Coef (95% CI)、p-value | 排除前6年新发痴呆的敏感性分析 |
| Supplementary Table 6 | Variables；Included (N=2048; 61%)；excluded (N=1315; 39%)；p value | 纳入与排除者比较 |

## 声称与实现的区别

| 论文声称什么 | 补充表实际有什么 | 公开代码实际算什么 | 同名或相近方法的区别 |
|---|---|---|---|
| 小腿围可代理肌肉量，按本样本性别切点定义低值 | 没有个人分档算例 | 未提供代码链接；本地仅实现正文严格小于规则 | 不是直接测定肌肉质量，也不是完整肌少症诊断标准 |
| 房颤与较快的椅子起立表现下降相关 | 敏感性结果及组水平预测轨迹 | 未提供代码链接 | 不等于房颤导致某个人下降，也不能据此开始或停药 |
| 较高炎症与较差肌肉轨迹相关 | 表4正式交互项均未达到显著性 | 未提供代码链接 | 不能把摘要的“exacerbated”解释为已证实的交互或协同因果效应 |
| 使用小腿围阈值分档 | 无两次个人测量的跌倒算例 | 本技能不读随访变化或计算跌倒关联 | 与仓库 calf-circumference-decline-falls 的纵向变化方法不同 |

## 原文内部不一致与限制

- 正文称切点来自第20百分位，但表1的 Low muscle mass 总计为164人（8.0%）。保留作者印出的切点，不以20%强制调整或推断个人百分位。
- 摘要泛称房颤关联肌肉量及肌力下降，正文结果表2显示总体房颤的小腿围和握力年度变化差异未达统计显著。科普摘要采用正文的较窄表述。
- 正文 Results 的房颤且高 IL-6 椅子起立轨迹为18.2→56.3秒，补充表2相应行是18.5→56.6秒。本技能不输出这些轨迹，不用它们反推个人模型。
- Methods 引用 Fig.1 说明样本排除，但正文 Fig.1 实为炎症箱线图，完整流程在 Supplementary Figure 1。
- 小腿围受脂肪和外周水肿影响；研究排除养老机构居住者和若干疾病人群，排除者更老且病负担更高。不能假定中国人群、住院者或养老机构人群具有相同有效性。
- 未用正文引用的其他论文填补本篇未明确的测量侧别、姿势或重复测量规则。
