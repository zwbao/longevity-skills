# 来源核查

研究设计：人体纵向观察队列ELSA的回归与联合中介分析，儿童虐待回顾性自报；
不是随机干预试验。采用指定medRxiv预印本v1（Taylor 等，2026），未经同行评审。

全部样本组：ELSA最初基线11,391人；本研究Figure 1从wave 3核心成员8,810人起，
7,145人完成生活史访谈，排除168人既存痴呆后6,977人，再排除545人结局资料不足
或回顾性报告较早痴呆后6,432人，排除984人未完成创伤经历问卷后，主分析5,448人。
2,574人至少一项协变量缺失并参与多重插补；完整病例敏感性分析2,874人。
Supplementary Table 1比较排除3,362人与纳入5,448人。同一ELSA样本内比较有/无
儿童虐待及有/无痴呆，不是独立训练/外部验证队列。Table 2随访痴呆557人、
非痴呆4,891人；完整病例痴呆298人、非痴呆2,576人。无个人预测模型验证组。

物种：人（human / Homo sapiens）；无本论文动物或细胞实验。

利益冲突：Disclosure statement声明作者无利益冲突。资助：Medical Research Council
MR/W006774/1；ELSA由National Institute on Aging R01AG017644及英国政府部门联合资助，
由National Institute for Health Research协调。未将资助误标为商业利益冲突。

| 论文声称什么 | 补充表实际有什么 | 引用代码实际算什么 | 同名或相关项目是什么 |
|---|---|---|---|
| 三项不利健康行为二元计数 | Tables 2/3有Health behaviour score均值/SD及Smoking、Physical inactivity、Alcohol的No/Yes比例，没有个人答案与总分配对 | dementia_trends_ELSA为痴呆结局判定和发病率趋势；不是本文三项计数的完整发布实现 | 其他ELSA健康生活方式分数不一定同项目或同阈值，本技能只用此文定义 |
| 儿童虐待与痴呆的群体关联，四类中介解释部分关联 | Table 4为OR/β、HR及95% CI；Table 7为随机化干预效应HR/CI和Proportion Mediated | CMAverse为通用g-formula等方法，非本文训练后个体风险模型 | 2026期刊版DOI 10.1080/20008066.2026.2751268为同题后续版本，不混用补充表编号 |
| 主要中介贡献来自心理健康 | Table 7及Figure 3比较仅心理健康、加入其他中介作混杂、完整病例与不调儿童SES | 没有本文个人“改变某行为可减少多少痴呆风险”的预测器 | 心理健康筛查工具不能由三项行为计数替代 |

## 全部补充表与图

同一个media-1.docx已完整读取，没有额外独立Appendix、eMethods或电子表格链接。

| 定位 | 列名/内容 | 与计算的关系 |
|---|---|---|
| Table 1 | Variable；Excluded N (%) / Mean (SD)；Included N (%) / Mean (SD) | 纳入排除样本比较，无计分参数 |
| Table 2 | Sample characteristics N=5,448；Complete case data N=2,874；Imputed data；Variable；N (%) / Mean (SD)；Missing data N (%)；% / Mean (SD) | 三项No/Yes及总分均值，没有个体算例 |
| Table 3 | Child abuse No/Yes；Dementia No/Yes；Variable；% / Mean (SD) | 分组描述，无个体预测值 |
| Table 4 | Analysis；Category；Mediator；OR/β；95% CI；HR；95% CI | 两类关联及敏感性分析，不作计分权重 |
| Table 5 | Analysis；OR；95% CI；HR；95% CI | LDL单独定义敏感性分析，无本技能参数 |
| Table 6 | Analysis；Education definition；IPW；OR/β；95% CI | 教育与童年虐待敏感性分析，无本技能参数 |
| Table 7 | Effect；Primary analysis、Mental health only、Mental health only adjusting for other mediators、Not adjusting for childhood SES、Complete case各组的HR/95% CI | 群体中介效应，不是个人风险表 |
| Figure 1 | 二元中介回归森林图，两种敏感性分析 | 无三项个人输入/总分 |
| Figure 2 | 连续中介回归森林图，两种敏感性分析 | 无三项个人输入/总分 |
| Figure 3 | RTE/RNIE/RNDE森林图，四种敏感性分析 | 无三项个人输入/总分 |

## 原文内部差异及处理

Table 1的纳入组痴呆数为513（9.4%），而正文/摘要和Table 2为557（10.2%）。
Table 2中原始样本Depression、Anxiety行与Table 1及Table 2插补列的标签/数值对应
看起来互换；其Child abuse原始“Yes”印为88（7.3%），不能与其N及No人数对齐。
Table 7主分析若干置信区间上限低于点估计（如Rte 1.80的上限1.78），与正文有差异。
这些都在原DOCX单元格中核对，不能自行纠正后拿来构造个人测试。
本技能不使用这些冲突单元格作为常数。人数描述优先写清定位，不默默合并。
正文Methods提及censoring by wave 10，Figure 1则写结局至wave 11/October 2024；
不据此生成个人随访预测时间窗。

正文三项行为定义及相加规则没有上述问题，足以实现计数。量表均值和关联结果
不放进个人结果，更不能将论文中的“约18%中介”当作用户可获得的降风险百分比。
完整访问路径、版本和测试缺口见[contract.md](contract.md)。
