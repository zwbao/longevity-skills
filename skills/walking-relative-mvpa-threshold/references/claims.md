# 原文核对

- 研究设计：芬兰AGNES社区老年人观察性纵向队列，2017–2018基线、2021–2022随访；不是随机试验。
- 样本：正文联系2791人，报告基线1021人（57%女性），实验室910人，联合心率/加速度有效409人，随访分析295人（62%女性）；基线75、80、85岁。没有另设验证组。Table 1步行距离基线291、随访236，FTSTS基线291、随访295，成对FTSTS 291；相对MVPA原始数据291，回归多重插补后n=295。
- 原文差异：eFigure 1“Baseline questionnaires and interviews”印1062，与正文1021不一致，保留两处写法，不自行修正或合并。eFigure 1还列起搏器排除19、心律失常35、无效测量19；联合测量409至随访295的失访/排除合计114。
- 物种：人（human；Homo sapiens），本文只有人体研究。
- 利益冲突：Conflicts of interest明确“None declared.”。资助为芬兰科学院及欧洲研究理事会；不把资助误写成商业利益冲突。
- 年份：2026，卷81期10；作者Hyvärinen等，DOI 10.1093/gerona/glag219。

| 论文声称什么 | 补充表里实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
|---|---|---|---|
| Exposure给出个人步行PAEE乘142/187 | 无另一个切点公式或个体切点算例 | 全文及附件未链接研究专用代码仓库；未声称克隆过 | 不等同于VO2储备或心率储备的相对强度方法 |
| 较高相对MVPAEE与较小6MWD下降相关 | eTable 1：Absolute cut-points/Relative cut-points下的β、95% CI；结局是6MWD和FTSTS绝对变化 | 未提供个人预测实现 | 不是标准六分钟最大努力步行测试，也不是运动干预效果 |
| 活动段时长没有稳定的独立关联 | eTable 2、3：两类cut-points下βilr、95% CI；30秒、1、5、10、30分钟组，Bouted vs Non-bouted、Total MVPAEE vs Light PAEE两行；分别对应6MWD、FTSTS绝对变化 | 未提供可执行的活动段识别/回归模型 | 不把正文或补充表系数当个人风险分数 |
| 重分配预测展示组成差异 | eFigure 3两图：Light to MVPA、Non-bouted to bouted；绝对中心25.9/4.0/1.2，相对25.3/4.4/1.4 kJ/kg/day | 未提供图形重建代码 | 这些人群中心不作为个人输入默认值 |

正文Tables 1–4均已阅读：Table 1为描述统计；Table 2为标准化回归β及CI；Tables 3–4为不同bout时长的组成回归βilr及CI。表格有个别不一致区间（如eTable 2绝对切点10分钟项），未擅自更正，也未用于计算。

补充文件 `glag219_supplementary_data.docx` 已完整解压读取正文和表格；eFigure 1查看PNG，eFigure 2/3读取EMF内全部文本标注及图注。eFigure 2印r=0.86、95% CI 0.83–0.89，仅是队列相关，并非个人预测准确度。图中没有个人切点示例。

## 来源与访问记录（2026-12-04）

- [出版商文章页](https://academic.oup.com/biomedgerontology/article/81/10/glag219/8782782)：访问遇验证页；搜索索引有全文片段，最终以以下完整XML/HTML核对。
- [PMC全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13626715/)：HTTP获取完整HTML。
- [Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13626715/fullTextXML)：完整全文、表格及附件清单。
- [PMC附件链接](https://pmc.ncbi.nlm.nih.gov/articles/instance/13626715/bin/glag219_supplementary_data.docx)：直接访问返回验证页；通过[Europe PMC附件ZIP接口](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13626715/supplementaryFiles)成功取得同名docx。清单只有此补充文档，另两文件为正文Figure 1的gif/webp，不是其他补充表。
- [AGNES数据目录](https://doi.org/10.17011/jyx/dataset/83811)：直接连接超时，Jina读取JYX官方页成功；标注个人信息保护下限制使用，目录没有文件，数据需协议申请。未申请、未下载个体数据。
- OpenAlex列出的JYX出版版PDF连接超时；已有PMC/Europe PMC完整期刊版，不拿预印本替代。
- 未使用本机订阅缓存，下载材料均留在 `/tmp`，未复制全文或附件到仓库。运行时无需下载。
