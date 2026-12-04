# 证据核对

研究：McFarland 与 Valera（2026），medRxiv v1，预印本，未经同行评审。研究设计是横断面观察，不是临床试验，也不是纵向脑龄变化。招募期 2020–2026，远程测验，无受伤前认知基线或独立验证组。

全部样本组：210 名有脑损伤及认知数据的合格女性，排除 3 人后 207；有伴侣相关脑损伤 139 人，无此损伤 68 人，均经历伴侣身体暴力。十次及以上组 34 人（表 S1），不同领域有效样本不同，不能把 34 当作所有认知分析样本数。精神运动速度四组有效人数 63、80、22、32（图 4），合计 197。全局认知有效 169，协变量齐全的调整分析 168。这里的“无损伤”分组指无伴侣相关脑损伤，不是排除一切非伴侣/童年脑损伤；后二者作为协变量。常模为 CNS Vital Signs 的参考人群，论文没有报告用于这一换算的独立常模样本量。

物种：人（human）；未包含动物或细胞实验。研究对象为女性，不能默认推广至其他性别、儿童或其他测验。

利益冲突：CWM 声明无利益冲突；EMV 受雇于 Massachusetts General Hospital，并获 NIH R01NS112694 资助。研究另有 Harvard Catalyst UM1TR004408、Harvard University 及附属医疗机构支持；CWM 获 Harvard-UK Fellowship 和 Clarendon Fund 支持。未见认知测验公司任职或专利声明。

| 论文声称什么 | 补充材料实际有什么 | 公开代码实际算什么 | 同名或近似方法区别 |
| --- | --- | --- | --- |
| 标准分可解释为各领域认知年龄 | 方法 pp.33–34 提供换算、均分和限幅；S12 印出15个每分年数 | 未提供代码仓库；本实现直接使用印出常数 | 非影像脑龄、非生物年龄时钟、非纵向衰老速率 |
| 十次以上组多个领域等效年龄较高 | S12 为逐人限幅后的组统计及CI | 无个体数据，未复算组统计 | 不由受伤次数推算个人结果；不返回人群CI作个人区间 |
| 精神运动速度限幅前后组均值不同 | S3均分、S12系数、方法限幅前均值可核对 | 本实现的线性阶段复现7.4和24.4年 | 不能先对均分限幅来替代逐人限幅 |
| global cognition 是核心领域标准分的均值 | S9解释NCI；S12明确无原始分年龄关系，不能换算 | 本实现不算NCI年龄，也不平均领域年龄 | 名称“全局认知”不意味着总脑龄 |
| 无效分数被剔除，可能低估受损程度 | 主文图5、方法说明Validity Indicator；未给自行重建标记的算法 | 只接收报告原有有效性，不推测努力程度 | 无效标记不是欺骗或无能力的诊断 |

## 附件逐表核查

取得的补充 PDF 含方法、补充文字、两幅图和十二张表。以下页码为印刷页码：

| 表 | 页 | 已读取列名与用途 |
| --- | --- | --- |
| S1 | 42 | Characteristic; All (n=207); No injury (n=68); 10 or more (n=34); P。样本特征及认知标准分 |
| S2 | 43 | Domain；Whole cohort / ≥1 partner-inflicted BI / ≥10 partner-inflicted BIs 下各有 n, Mean, t, PBonferroni。常模比较 |
| S3 | 43–44 | Domain; n (no /10+); No injury; Ten or more; d; 95% CI; P。提供复现用精神运动速度均分 |
| S4 | 44 | Threshold defining high exposure; n exposed; d; 95% CI; P。伤次数分组敏感性 |
| S5 | 44 | Handling of extreme counts; n; Gap (years); d; 95% CI。极端次数处理敏感性 |
| S6 | 44–45 | Covariate set; n; Partial r; P。协变量调整 |
| S7 | 45 | Injury definition; n (0 /10+); Absolute gap; vs uninjured; d。损伤定义敏感性 |
| S8 | 45 | Measure; n; r with cognition; P; r with injury count; P。潜在解释变量 |
| S9 | 45–46 | Cognitive test; Derived CNSVS domain; CNSVS test description。10个测验对应16个领域 |
| S10 | 46–47 | Domain type; Domain; n; \|r\| with injury count; P。速度/记忆关联 |
| S11 | 47 | Injury mechanism; n; Partial r; P。不同机制的关联 |
| S12 | 47–48 | Domain; Years per point; n; Gap vs population (95% CI); P; Gap within cohort (95% CI); P。十五个换算系数完整 |

S12 系数逐行抄录并冻结于 presets.py：Simple attention 32.79；Reaction time 2.04；Verbal memory 5.31；Motor speed 4.50；Composite memory 4.14；Cognitive flexibility 2.24；Executive function 2.19；Psychomotor speed 1.77；Visual memory 4.57；Reasoning 5.65；Complex attention 4.41；Processing speed 1.30；Social acuity 25.46；Working memory 6.31；Sustained attention 6.45。

图 S1 检验伤次数编码方式，图 S2 比较十次以上与无伴侣相关损伤组的标准化差异；均非个人预测图。补充封面点名 Data S1，但取得的 PDF 和附件列表不包含该数据文件，方法的“deposited dataset”与主文“upon reasonable request / will be uploaded”陈述不一致。具体访问路径和缺口保留在 contract.md。

## 不一致与解释限制

- 方法第34页极端分数外推方向的句子与较低分对应较年长的定义相反；本实现依据明确方向、S12正系数及可复现的限幅前结果，使用 k×(100−s)。
- 方法有关速度与记忆年龄斜率的概括也不作为计算规则：使用逐领域印出的系数，不能合成一种“速度系数”。
- 主文“Cognitive performance fell below population norms”有 composite memory 的重复/矛盾 PBonf 文字，技能不使用该 P 值；表 S2 才是逐域统计来源。
- 摘要称组内无脑损伤史对照；详细方法和表格实际按伴侣相关损伤分组，并调整非伴侣成人及童年损伤，因此报告使用后者限定。
- 研究自述可能有幸存者、参与者和无效分数排除偏倚；不能据这些偏倚推定某个用户实际损害更重。
- 没有诊断切点、个人预测区间、干预剂量或个人受伤前基线；报告不生成这些内容。
