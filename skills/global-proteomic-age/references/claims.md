# 论文、材料与实现的对应关系

研究设计：人群观察性病例–队列研究，前瞻随访疾病和死亡；生活方式关联部分为基线横断面分析。Whitehall II 为独立的死亡关联重复验证。本文为原创 Article，非综述、非随机试验。出版信息：Nature Aging 6:1437–1451（2026），在线日期 2026-06-29；PubMed PMID 42373948。

全部样本组：EPIC 质控后 17,473 人（质控前 17,841，排除 247 和 121）。主比较子队列 4,115 人，其中随访死亡 393 人；额外死亡病例组 6,048，死亡分析共 10,163 人、6,441 个事件。Supplementary Tables S1–S9 分别列出：主子队列 4,115；死亡病例 6,048；心血管病例 2,208；糖尿病病例 1,144；癌症病例 6,145；痴呆/AD 比较子队列 1,894；痴呆病例 1,043（Fig. 1 中 AD 为 709）；PD 比较子队列 4,000；PD 病例 503。各病种组与比较子队列存在结构性重叠，不能相加作为独立总样本。Whitehall II 纳入 6,240 人，1,643 死亡，采样时 45–69 岁；这是重复验证样本，不是 Global 权重训练集。

物种：人（human / Homo sapiens），无本文新做的动物或细胞实验。

利益冲突：Competing interests 声明无。资助致谢另说明部分 Whitehall II 测定来自 UCL–SomaLogic 学术产业合作，SomaLogic 提供专业支持并资助 2,213 份 SomaScan 检测；EPIC 数据在 Imperial–SomaLogic 研究协议下生成。原文称 SomaLogic 未参与设计、数据收集分析、发表决定或稿件准备。不能将“无利益冲突声明”扩写为“无产业合作”。

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名或相近项目的区别 |
|---|---|---|---|
| Global 预测年龄为五个 conventional 时钟预测年龄的平均 | Fig. 2A 是时钟特征和队列年龄差统计；Fig. 2B/S3 是预测年龄散点图，没有个人五输入输出表 | R 脚本 4 对五个 Predicted_Age 求和除以 5；本技能只实现此步骤 | 不是 Olink ProtAge，也不是单器官年龄 |
| Global age gap 为五个未标准化的校正年龄差的均值，再标准化 | 年龄差均值、SD、相关矩阵和疾病关联结果 | 先逐时钟 LOWESS，再分别平均 AgeGap 并 scale | 年龄差与 Global 预测年龄是不同输出；本技能不替代 LOWESS |
| Oh conventional 是五个组成时钟之一 | Fig. 6 另列 organismal 和各器官时钟 | organage 生成模型输出，R 选 Oh conventional | organismal 排除器官特异蛋白，不能作为 Oh conventional 的别名 |
| Global age gap 与死亡、多种疾病及部分生活方式相关 | Fig. 3–6 和 Extended Data 1–10 Source Data 为 HR、回归系数、区间和预测表现等 | Cox 关联与生活方式回归使用队列和协变量 | 不是个人风险方程，也不是改变一个生活习惯的因果效果 |
| 外部队列重复了死亡关联 | Whitehall II 结果见主文、Fig. 4A 和 Fig. S3 | 当前作者仓库主要为 EPIC 工作流，README 仍指向预印本 | 以本次同行评议期刊正文为定义依据，不能将旧 README 当作未发表论文 |

材料差异按出处保留：Results / Study population 写癌症 6,146、糖尿病 1,114，而 Fig. 1 和补充 Table S5/S4 分别印 6,145、1,144。本文样本清单按明确表格列数列示，同时保留该不一致，不静默修订论文。主文摘要及 Methods 称 24 种疾病加死亡；部分图注称“25 incident diseases”，不据此新增疾病模型。Discussion 末段说 kidney/lung/liver cancers，而具体 Results 与 Fig. 6 的器官关联包括 kidney/lung/stomach；本技能不输出病种风险。

绝对年龄仍存在平台和年龄依赖的校准偏差；论文自己承认需进一步改进绝对年龄预测。综合数值可计算，不代表已经取得临床有效性的个体验证。不能将观察到的关联转换成用药、剂量或寿命承诺。
