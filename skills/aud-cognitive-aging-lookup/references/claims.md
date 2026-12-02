# 证据与材料核对

来源：Hartz 等，2026，medRxiv v1，2026-09-23发布，DOI 10.64898/2026.09.22.26363720。预印本，未经同行评审；PubMed PMID 42818401列为Preprint/Journal Article，不是综述。

研究设计：COGA家系纵向队列提供长期饮酒史；本文模型以认知测评时年龄、终生AUD史及交互解释测评成绩，并加入测试站点随机效应，没有报告个人重复认知测量的时间斜率。技能按主分析标记cross_sectional，不把平均25年饮酒史观察期解释为25年重复认知随访。

全部样本：背景COGA池17,885人、2,246家系；lifespan目标样本6,322人；Methods称本次lifespan队列1,451人，2020–2024最近评估时至少40岁且有既往评估。Results与表1分析样本1,421人，其中无AUD史513人、AUD史908人（合计1,421）。未说明少30人的完整排除流程，不能把1,451当作模型样本。表1性别570男、851女；种族/族裔326非西班牙裔黑人、99西班牙裔、970非西班牙裔白人、26其他；当前饮酒1,072、既往饮酒329、从未饮酒20。无独立外部验证样本；无AUD史组并不等于终生不饮酒组。

物种：人（human / Homo sapiens）；论文自己的研究未进行小鼠或其他动物实验。引言中的动物机制文献不算本研究物种。

利益冲突：Disclosures称SMH收到Novo Nordisk演讲费。资助为NIH NIA、NIAAA与NCATS相关项目；没有将这一披露改写成“无利益冲突”。

| 论文声称什么 | 正文/补充表实际有什么 | 公开研究代码实际算什么 | 同名或相关方法的区别 |
| --- | --- | --- | --- |
| AUD史与更陡的年龄相关认知差异相关 | 表2总认知、流体认知交互为负；晶体认知交互不显著。表3只给总认知的等效年数 | 未列公开研究代码；Data/Code只说向作者合理申请数据 | 不是经个体认知测试拟合的脑龄时钟，也不是痴呆风险方程 |
| 终生病史较当前饮酒指标更能捕捉本文关联 | 补表1–5分别列终生AUD、症状数、最大24小时饮酒、当前状态、当前每周饮酒模型 | 未重跑SAS/R分析；不能确认原始变量编码 | AUDIT-C是筛查量表，不能替代本技能的终生AUD病史输入 |
| 随年龄增加，AUD对应的等效认知年数更大 | 表3提供45至75岁每5岁的点估计与区间 | 本技能只查表，不重建站点随机效应或原始回归 | 不是戒酒后可恢复的年数，不是个人纵向衰老速度 |

## 已打开的每张表及列名

正文表1（PDF第6页）：Overall、No AUD、AUD；每列列样本量、年龄、观察年数、性别、种族/族裔、饮酒史、每周饮酒、AUD标准数、认知综合分。正文提到max drinks的组间中位数，但该表PDF文本没有对应行；不纳入个人输出。

正文表2（第7页）：Alcohol variable interaction with age；Total Composite、Fluid Composite、Crystallized Composite，各有Estimate、95% CI、p-value。只列交互项，不是完整计算模型。

正文表3（第8页）：Baseline Age、Estimated cognitive aging equivalent to AUD [95% CI]；技能全部数值来自这张表。

补表1（第9页）：Outcome Variable；Intercept、Age、AUD、Age x AUD，每项下为β、95% CI、p。三行分别为Total、Fluid、Crystallized Composite。总认知点系数为113.0、−0.2、4.0、−0.09，舍入限制见contract。

补表2（第9页）：Outcome Variable；Intercept、Age、AUD symptom count、Age x AUD symptom count，各有β、95% CI、p，三种认知结局。

补表3（第9页）：Outcome Variable；Intercept、Age、Max drinks、Age x max drinks，各有β、95% CI、p，三种认知结局。PDF抽取出现数字折行，本技能不读取这些系数作为常数。

补表4（第9页标题、第10页数据）：Outcome Variable；Intercept、Age、Current drinker、Age x current drinker，各有β、95% CI、p。

补表5（第10页）：Outcome Variable；Intercept、Age、Current DPW、Age x current DPW，各有β、95% CI、p。

补表4/5存在需作者核对的对应问题：标为current drinker的补表4交互约−0.001、总认知p=0.48，与正文表2的drinks per week行对应；标为Current DPW的补表5交互约−0.08、总认知p=0.11，与正文的current/former状态行接近。不能自行交换表名或宣称已纠正；本技能不使用这两表的计算参数，故不影响表3查值。

全文Supplementary Tables章节及PDF已读全；未列其他Appendix、eMethods或独立补充文件。Data/Code无公开代码仓库、Zenodo或OSF研究数据链接。全文中R-project链接只是统计软件来源，不是本文分析代码。获取路径及访问限制记录于contract，不把未公布的完整协方差矩阵替换成猜测值。
