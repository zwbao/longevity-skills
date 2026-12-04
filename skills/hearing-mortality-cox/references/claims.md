# 证据与原文核对

研究设计：人群队列个体参与者数据荟萃分析，另有独立挪威队列复现。Europe PMC/PubMed出版类型为Meta-Analysis、Journal Article；不是随机试验或综述性建议。

全部样本组：正文表1 IPD合并13 851人（男6228，女7622，性别缺失1），来自澳大利亚BMHS、冰岛AGES-RS及美国NHANES；独立NTHLS复现50 277人（男23 532，女26 745）。
摘要和Methods列BMHS 2689、AGES-RS 5171、NHANES 5992，三者相加13 852，与合并数不一致；
附表3/5又列5172、2687、5992。附图1把合计13 851误排为13 581；不默默修正或用它们反推参数。
附表4复现组表头50 267与正文50 277亦不一致。
主文表3听力损失者按助听器使用分层：IPD使用1399、不使用5188；挪威使用1878、不使用10 219；不是随机分组，不能把粗死亡比例当成治疗效果。

物种：人（human / Homo sapiens）；没有动物或细胞实验。

利益冲突：原文Declaration of interests p10记载Bamini Gopinath（BG）工资由Cochlear Ltd共同资助；其余作者声明无利益冲突。按论文如实保留，不能写成全部无冲突。

| 论文声称什么 | 补充材料实际有什么 | 发布代码实际算什么 | 同名或相近研究区别 |
| --- | --- | --- | --- |
| 听力损失与死亡相关 | 附表4 p13–14分别列IPD和挪威全协变量HR；p13足以作已知状态的相对比较 | 正文只写SAS 9.4，没有发布模型实现或拟合对象 | 主文表2未调整助听器，不能和附表4拼接 |
| 助听器使用与较低死亡相关 | 附图2–3说明collider及未测混杂，附表4给调整HR | 未提供可复现的个体输出 | Choi等2024年美国研究是另一论文，不替入其参数 |
| 挪威方向复现 | 附表4 p14另列系数；附表1定义部分不同 | 未发布统一预测器 | 不能混用IPD的Angina和挪威Heart attack系数 |
| 生存曲线按听力类别分开 | 主图2、附表6；没有个体基线生存函数 | 没有绝对风险预测代码 | 人群曲线不能等同个人寿命 |

## 附录逐项检查记录

| 材料及印刷页码 | 列名/内容与计算用途 |
| --- | --- |
| 附图1 p2 | 各队列听力与死亡资料纳入流程；含合计排印差异，不用于计算 |
| 附图2–3 p3–4 | hearing loss、hearing aid use与死亡的因果图，提示选择偏倚/未测混杂 |
| 附表1 p5–7 | Australia、Iceland、United States、Norway；教育、吸烟、疾病、噪声、助听器问卷定义 |
| 附表2 p8–9 | AGES-RS/BMHS/NHANES的All/Male/Female/p-value；均值、比例、听力分类，无个人示例 |
| 附表3 p10–12 | 三队列All/Male/Female死亡百分比及χ² p-value；不是调整模型的绝对风险 |
| 附表4 p13–14 | All-Cause/CVD-Related Mortality；Adjusted HR (95% CI)、p-value；实现仅用p13点估计 |
| 附表5 p15–18 | 三队列各自n (%)、Deaths (%)、Adjusted HR (95% CI)、p-value；听阈连续和分档的不同模型 |
| 附表6 p19–20 | Participant’s Status及Years of Follow-up 0/3/6/9/12/15；At risk、Dead、Censored |
| 附表7 p21–23 | LOSO、one-stage stratified、two-stage、fixed/random effects、Q/I²；模型稳健性，不是个人预测例子 |
| 附表8 p24–25 | 使用/不使用助听器分层的三队列n、Deaths、Adjusted HR、p-value；不能替入附表4 |

全部关键点估计以p13图像及文本双重核对，保留原有四舍五入。未从任何其他论文、记忆或第三方输出补常数。
