# 研究与材料核查

论文：Menon 等，medRxiv 2026，DOI 10.64898/2026.07.20.26358509，v1发布于2026年7月22日。预印本，未经同行评审。

研究设计：Canadian Health Survey on Seniors (CHSS) 横断面公开微观调查数据的二次分析，不是纵向随访、随机试验或临床预测模型验证。

全部样本组：原调查约42,000名受访者；排除暴露、结局或协变量缺失/不确定/拒答后32,756人。是同一个分析样本按不同暴露分组，不存在独立病例对照队列、训练集、外部验证集或干预组。调查权重代表约500万人；不能把加权人数当成实测样本数。范围为加拿大十省社区居住、年龄65岁及以上者；排除机构居住者、军队成员、原住民保留地或定居点及指定北魁北克地区居民。

物种：人（human；Homo sapiens）。没有动物或细胞实验；正文只用人群称谓，学名是物种说明，不是原文逐字引语。

利益冲突：文章页 Competing Interest Statement 明示作者无利益冲突。未见独立 Funding Statement，不能据此推断没有经费。

所有材料链接和获取方式见[产品合同](contract.md)。Data/Code只有向作者合理申请数据的声明，未列可克隆仓库或公开分析数据文件。没有为运行本计数方法下载CHSS原始样本。

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
| --- | --- | --- | --- |
| A是因口腔问题进食不适，B是因口腔问题回避食物，C是较差自评口腔健康 | Table A3明示Exposed=1、Unexposed=0，并将其相加；A8–A10图注明示四档 | 无公开作者代码；本地脚本只实现此计数 | 不等于FRAIL、口腔临床检查或其他口腔衰弱量表 |
| ECS较高与多种脆弱性结局相关 | A3–A4描述各档调查加权比例，A5–A13为关联模型 | 本地不实现关联回归或将OR换算为概率 | ECS是暴露计数，VCS是另一种结局累加，二者不可互换 |
| 三项暴露与孤独、害怕跌倒、非正式照护有不同强度的关联 | A8含调整后OR；C与照护关联的CI跨1、p=0.109 | 不把不显著关联表述为已证实因果或个人治疗效果 | 害怕跌倒不是实际跌倒事件；非正式照护不等于必须入住机构 |
| 横断面关联可作为进一步研究的线索 | 无纵向、干预或外部验证数据表 | 不提供预测时间窗、干预收益或药物指令 | 不属于已验证的预后风险工具 |

## 已打开的表和图注

| 材料 | 表头/字段与可用于本方法的内容 |
| --- | --- |
| 正文Table 1 | Variable、Category、Weighted Number、Weighted Prevalence (%)；人口与暴露/结局分布 |
| 正文Table 2 | Outcome、Category、Primary Exposure、Weighted %、SE、95% CI；Exposure A描述统计 |
| 正文Table 3 | Characteristic，按Loneliness、Fear of Falling、Receipt of Informal Home Care分组的OR、95% CI、p-value；调整回归，不含截距 |
| 正文Table 4 | 同三结局OR、95% CI、p-value；Exposure A未调整模型，不含截距 |
| Appendix A1–A2 | Outcome、Category、Exposure B/Primary Exposure、Weighted %、SE、95% CI；B/C描述统计 |
| Appendix A3 | Variable、Category、No/Low/Medium/High Exposure n(%)；各档中的暴露及ECS得分，末尾计分注释 |
| Appendix A4 | Outcome、Category、Exposure Score Level、Weighted %、SE、95% CI；ECS组别描述统计 |
| Appendix A5 | Characteristic及三结局OR、95% CI、p-value；全部暴露同入模型 |
| Appendix A6 | Exposure、OR(95% CI)、SE、p-value；ECS对VCS的有序模型，未印概率所需阈值 |
| Appendix A7 | Exposure、OR(95% CI)、SE、p-value；三项暴露对VCS的有序模型，未印阈值 |
| Appendix A8 | Characteristic及三结局OR、95% CI、p-value；暴露与协变量调整模型 |
| Appendix A9–A10 | Characteristic及三结局OR、95% CI、p-value；B、C分别模型 |
| Appendix A11–A13 | Characteristic及三结局OR、95% CI、p-value；B+C、A+B、A+C组合模型 |
| 正文Figs 1–3；Appendix Figure A1、Figs A2–A7、Figures A8–A12 | 已读图注；分别为A组比例、相关热图、B/C组比例、ECS四档比例与有序回归OR。仅A8–A10图注提供个人评分映射，未从图像估读数字 |

## 原文不一致与处理

- 正文 Methods 写2019/2020参考期，网页伦理声明写2019/2022；文档以正文2019/2020为准并保留差异，不另查一个不同数据集替换。
- 正文称VCS有四级，Table 1及A3的Vulnerability只列Low/Medium/High三档。ECS本身的0–3四档一致；本技能完全不实现VCS。
- 正文将Model 4指为A6、Model 5指为A7，但附录实际A6标题为Model 5（ECS），A7标题为Model 4（三暴露）。按附录实际内容记录。
- 正文提到描述性 Tables 6、7、8，但唯一附录实际编号为A1–A13，未发现额外同名文件。附录A6–A8实际是回归表，不假装是另三张描述表。
- 正文Study Objective有“Poor/Good”字样，Methods清楚定义为Poor/Fair，与全文主题及附录图注一致；计分按Methods。
- Table 3说明中的部分参照组文字与实际行标签/表下注释不一致；本技能不使用这些回归系数，不重构模型。

这些差异均不改变已明确印出的ECS定义，但限制将此预印本扩展为临床预测工具。
