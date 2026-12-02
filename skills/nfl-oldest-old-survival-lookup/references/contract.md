# 产品合同

1. 用户提供自己的Simoa血浆NfL浓度（附单位）、年龄、明确选择的研究参照队列及时间窗口；性别为可选背景。
2. 技能内置从Lorenz等（medRxiv，2026，v1）扩展数据表8提取的全部22个浓度行、66个浓度与窗口组合，用户不需要查找任何公开附件。
3. 报告只展示印出浓度点在固定协变量下的队列存活概率、限制平均生存时间（RMST）、各自95%置信区间及相对该队列中位NfL的RMST月差；不能重建连续模型、调整个人年龄/性别/ADL、估计个人剩余寿命或因果获益。

本流水线已授权按此范围构建，无额外发布步骤。

## 可行性与来源

- 正文：[PMC13738850](https://pmc.ncbi.nlm.nih.gov/articles/PMC13738850/)，通过网页及[Europe PMC全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13738850/fullTextXML)读取。
- 期刊附件清单：[medRxiv supplementary material](https://www.medrxiv.org/content/10.64898/2026.10.17.26365798v1.supplementary-material)，列出唯一文件`365798_file02.docx`，内容为Extended Data Methods, Tables and Figures。
- PMC对应附件：[`media-1.docx`](https://pmc.ncbi.nlm.nih.gov/articles/instance/13738850/bin/media-1.docx)。直接下载遭访问验证；实际从[Europe PMC supplementaryFiles](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13738850/supplementaryFiles)取得完整ZIP，CRC检查通过，再读取其中DOCX的全部正文、表格及图注。ZIP中其他文件为正文图的webp/gif版本。
- 已读取Extended Methods 1.1–1.4.5、Extended Data Tables 1–10和Figures 1–3图注。DOCX的外部链接只有一篇队列设计参考文献；没有另列GitHub、Zenodo或OSF。正文明确分析代码和受限个体数据须向通讯作者申请。本技能不声称运行过作者代码或重做生存拟合。
- 无本地订阅全文缓存；所有下载文件仅在临时目录，未将全文或原DOCX复制到仓库。`data/table8.csv`仅冻结用于计算的数值事实。

计算只需表8印出的数值，没有推导或拟合任何常数。扩展方法1.4.3说明基线为4自由度限制性立方样条、NfL以原始pg/mL输入，但未印出完整拟合系数、结点和基线函数，无法重建连续预测；这不妨碍严格按表8查已印出点。未把Cox HR或MFP形式当作RMST公式。

## 表8字段与精度

原表按队列分块：浓度；每个窗口下RMST及95%CI（年）、Δ（月）、S(τ)及95%CI（百分数）。荷兰和丹麦百岁队列各7个浓度点，窗口1、2、3年；丹麦九十多岁队列8点，窗口2、4、6年。对应CSV字段为`cohort,nfl_pg_ml,horizon_years,rmst_years,rmst_ci_lower_years,rmst_ci_upper_years,rmst_difference_months,survival_percent,survival_ci_lower_percent,survival_ci_upper_percent`。

RMST保留两位小数，月差及概率保留一位小数；表中`0.0`不是数学上的零风险保证。月差照抄，不从舍入的RMST做差。没有月差置信区间，因此不补造。参考中位NfL分别为50.5、49.3、34.1 pg/mL，均来自表8。

`--targets`和邻点比较是工具加的描述性差值，只比较相同队列与相同窗口的表值。RMST差用年，概率差用百分点。它不同于表中作者从未舍入模型结果得到的Δ（月），报告明确二者精度来源，不推导因果解释或差值置信区间。

## 复现与验证状态

先写`tests/test_manifest.py`：三个队列100 pg/mL下全部9个窗口的7项输出逐项等于原表；另验证荷兰50.5 pg/mL、3年时的RMST和概率及区间。测试在脚本尚未存在时失败，之后才写查表实现。测试的期望数字独立抄自原表，没有以脚本输出作为期望值。

例如荷兰100 pg/mL、3年：RMST 1.50（1.36, 1.65）年，Δ −2.3月，S(τ) 12.6（7.9, 17.3）%。精确匹配印出数字，容差为零。正文把这一概率约写为13%，本技能采用更精细的表8数字，不用摘要/正文舍入值替换表格。

预印本，未经同行评审；`validation.status`保持`draft`，并保留全部复现示例。成功复现的是已印出点的查表读出，不是模型重新拟合或外部临床验证。

## 输入边界

NfL范围0–10000 pg/mL为工具级错填检查，不是临床参考区间，随后还要精确命中所选队列的表点。ng/L到pg/mL为1，ng/mL到pg/mL为1000，是单位定义，不是模型参数。未核实LOINC，不填。

年龄92–107来自研究总体；≥100和<100用于检查参照组是否为百岁/九十多岁，不是作者风险分层阈值，也不宣称该区间每个年龄都经过单独验证。年龄不对模型重新校准。荷兰研究入组自报认知健康；丹麦为人群队列。选择队列不代表用户实际属于它，更不能外推为中国人群绝对风险。血清、脑脊液及未经校准的检测平台不在合同内。
