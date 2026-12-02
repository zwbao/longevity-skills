# 论文与可计算内容核对

来源：Colcord 等，*Enhancing fall risk assessment in the oldest old: The interplay of cognition and gait speed.* GeroScience，2026，DOI [10.1007/s11357-026-02516-0](https://doi.org/10.1007/s11357-026-02516-0)。开放获取，CC BY 4.0；这里转录少量方法参数和表格数值并作中文解释。

- **研究设计**：The 90+ Study 纵向观察性队列，约每半年访视；基线步速/认知分组关联后续跌倒次数。负二项广义线性混合模型含个人随机截距，以log person-years为offset。不是随机试验、干预效应或临床预测工具验证。Europe PMC记录42734897的出版类型为Journal Article。
- **全部样本组**：研究共入组2061人，其中1388人接受面对面评估；183人没有同次完整跌倒、已完成4MWT和认知资料（跌倒9、认知22、4MWT 152），剩1205人；另排除106人无后续跌倒信息，主分析1099人，女性749、男性350。其余673人未面对面评估。来源最初为加州Leisure World Cohort Study存活者，2014年起扩展招募；不是独立外部验证队列。平均年龄93.2岁、范围90.0–103.3岁；女性90.0–103.3，男性90.0–101.9；平均随访4.0年、范围0.2–16.2年。
- **次要分析**：不使用助行器组604人（女性389、男性215）；基线或此前无跌倒组596人（女性407、男性189）；把110名未完成4MWT但有随访者纳入慢步速后共1209人（女性850、男性359）。另排除4名教育程度插补者复核。均为同一研究的亚组/敏感性分析，不是独立验证。
- **物种**：人（human）。没有动物或细胞实验。
- **利益冲突**：已核对Ethics declarations / Conflicts of interest，作者声明无利益冲突。Funding列出 National Institutes of Health grants R01AG021055、T32AG073088，以及 Foundation for Physical Therapy Research 的 Promotion of Doctoral Studies (PODS) II Scholarship；资助方未参与设计、方法、招募、收集、分析或论文准备。

| 论文声称什么 | 正文/补充表实际有什么 | 公开代码实际算什么 | 同名或相近方法是什么 |
|---|---|---|---|
| 四米步行可划分队列内相对慢步速 | Methods印出4 m/time(s)，女性<0.56、男性<0.69 m/s | 未发布代码；本技能按印出规则实现 | 不是常用1.0 m/s阈值；不是TUG或虚弱量表 |
| 将步速和认知联合分四组 | Methods将CIND和dementia合并为认知损害，四组均明确 | 未发布认知分类器；技能必须接收既有诊断 | 不是用主观记忆抱怨定义的motoric cognitive risk，也不诊断痴呆 |
| 性别不同，分组与跌倒发生率关联不同 | Table 2完整列出未调整、人口学调整、人口学+共病调整三套模型 | 技能仅冻结主文强调的人口学调整Women/Men列 | 不是个体概率、危险比HR或连续步速风险方程 |
| 亚组及未完成测试的敏感性结果 | Table 3a/b/c有另一套IRR；没有补充文件 | 技能不自动切换亚组，也不虚构完成时间 | 不混合总体与亚组估计，不推算助行器效应 |
| 跌倒发生率轨迹随时间改变 | Fig. 3为协变量固定于均值的模型曲线 | 没有公开完整系数或拟合代码；技能不重建轨迹 | 不是个人纵向预测或年度概率 |

## 逐表检查

- **Table 1 Characteristics**：Women (N=749)、Men (N=350)、All (N=1099)；行包括年龄、随访、种族、教育、居住、助行器、既往跌倒、Gait/Cognition Category。年龄用于适用范围，其余不冒充个人输出。
- **Table 2**：列组Unadjusted、Demographic-adjusted、Demographic and comorbidity-adjusted，各含All、Women、Men；单元格IRR (CI)。行None (reference)、Slow gait、Impaired cognition、Both (slow gait + impaired cognition)。本技能仅使用Demographic-adjusted的Women、Men。
- **Table 3**：列Gait/Cognition category、All、Women、Men，IRR (CI)；分块a) No device at baseline、b) No falls at baseline、c) Including participants who did not complete the 4MWT。仅用于核对，不作为本技能查表。
- 期刊HTML、PDF及所有文章链接未列补充表、Appendix、eMethods、代码或公开数据仓库。数据声明为因隐私不公开、可合理申请；不将未取得个体数据描述为没有数据。

## 所用查表值

| 研究组 | 女性IRR (95% CI) | 男性IRR (95% CI) |
|---|---|---|
| none | 1.0 (-) | 1.0 (-) |
| slow gait | 1.33 (1.03–1.72) | 1.70 (1.15–2.50) |
| impaired cognition | 1.06 (0.83–1.36) | 1.75 (1.21–2.53) |
| both | 1.35 (1.06–1.73) | 2.34 (1.66–3.30) |

上述为Table 2人口学调整列，与摘要及Results中的相应段落一致。模型控制研究时间、基线年龄、教育并处理性别交互；技能只读调整后的组关联，不用用户年龄重算回归。表2脚注对总体模型性别主效应的列举与Methods的文字详略不同，不影响本技能使用已经印出的性别分层IRR。

## 不确定性和原文内部差异

- 作者在Discussion明确说切点旨在区分本队列相对快慢，尚不能作为临床阈值；主要为白人（98.6%），并有较高教育水平，缺乏独立外部验证。
- 跌倒由参与者或知情者回忆报告，半年访视；回忆偏差可能随认知而异。初访回顾上一年，随访回顾上次访视以来；超过52次的少量值截为52。这个计数结局不等于“至少跌倒一次”的概率。
- Table 1基线无助行器为447人（259女性、188男性），但Results/Table 3a无助行器分析为604人（389女性、215男性）；Table 1过去一年无跌倒为622人，而Table 3b无基线或此前跌倒为596人。保留各自出处，不自行重建筛选规则、不合并分母；本技能不选择这两个亚组。
- 未完成步行的人在主分析被排除，其敏感性分析并不授权为个人填写0步速或0秒。慢步速组也不能据此决定活动限制或助行器选择。

所有可计算常数的来源及验证范围见 [contract.md](contract.md)。
