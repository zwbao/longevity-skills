# 产品合同与可行性

1. 用户提供同一次空腹血糖、甘油三酯及单位；年龄和性别可选。数据类型为常规化验（routine_labs）。
2. 技能已核查论文正文及表图，运行时不下载公开数据，也不要求用户提供论文或群体数据。
3. 报告仅给出印刷公式的连续读数与输入情景下的数学变化；不应用尺度未核准的切点，不输出诊断、个人概率或药物建议。

依据：Simental-Mendía 等，Metabolic Syndrome and Related Disorders，2008，
6(4):299–304，doi:10.1089/met.2008.0034。执行日期：2026-11-30。
本任务是已授权流水线实现，不需要再次确认产品合同。

## 先核查再实现

- [出版社文章页](https://journals.sagepub.com/doi/abs/10.1089/met.2008.0034)：
  可读题录、摘要及页面链接；PDF 跳回受限访问页，全文路由超时。
- [作者上传的六页正式全文](https://www.researchgate.net/profile/Luis-Simental-Mendia/publication/23642877_The_Product_of_Fasting_Glucose_and_Triglycerides_As_Surrogate_for_Identifying_Insulin_Resistance_in_Apparently_Healthy_Subjects/links/0c96052b3068a487e1000000/The-Product-of-Fasting-Glucose-and-Triglycerides-As-Surrogate-for-Identifying-Insulin-Resistance-in-Apparently-Healthy-Subjects.pdf)：
  已用网页工具读完 PDF 文本，包含 Table 1、Table 2、Figure 1 标注、讨论和参考文献。
  ResearchGate 文章页标记作者 Luis E Simental-Mendía 于 2013-12-19 上传。
  直接 curl 下载返回 HTML，页面截图不能完整取得，因此以可读取的 PDF 文本核查；未声称做完图像目视校对。
- 正文和可访问出版社页面未列 Supplementary Tables、Appendix、eMethods、GitHub、Zenodo、OSF 或其他释放的代码数据。
  Europe PMC 题录（PMID 19067533）标记 `hasSuppl=N`、`inPMC=N`、`inEPMC=N`。
  OpenAlex W1967999753 只列出版社及 PubMed，没有额外开放全文位置。
- 机器无用户指定的图书馆缓存目录。没有向仓库复制全文或缓存文件。

所需计算只有两项输入、自然对数、乘法和分母 2，全部见第 300 页 Definitions；
没有缺失回归系数。Figure 1 的 4.65 是公开切点，但由于尺度问题不用于个人分类。
因此按流水线规则 2–3 实现草稿连续读数，`validation.status=draft`。

## 公式与尺度

Definitions 印刷公式的关键片段是：

> Ln[fasting triglycerides (mg/dL) × fasting glucose (mg/dL)/2]

乘号按 PDF 提取字符正规化。计算为 `ln(TG * FPG / 2)`，没有校正、拟合或反推常数。
Table 1 女性组血糖、TG 和 TyG 均值分别为 94.7、162.2、4.75，男性为 95.8、200.5、4.83。
把两项边际均值直接代入印刷公式会落在约 9 的尺度，表格和图注则在约 4–5 的尺度。
**均值的函数不等于函数的均值**：这些数字只能提示疑点，不能当作个人算例，也不能据此确定正确括号。

将 2 移到自然对数外是另一种数学函数。虽然尺度看似更接近，论文未给可核验的个人输入输出，
也没有公开个体数据可独立核对，所以不实施该改写，更不把 4.65 换算到另一尺度。
本技能不实现分类器；4.65 只在预设中作为注明出处的历史数字，报告解释其未采用的原因。

Table 2 为代谢状态及 HOMA-IR 分组的汇总均值；Figure 1 为 ROC 曲线与切点性能。
两者都没有一位受试者的 TG、血糖和对应 TyG。不能拿群体诊断性能或抄录切点冒充公式复现。
`tests/test_manifest.py` 先于实现写入，测试对印刷公式作逆运算校验，并检查单位、问题输出和情景行为；
没有把脚本生成的数字作为论文期望值。Table 1 的两项均值只是软件输入夹具，测试中明确其非个人身份。

## 输入与输出约定

- 规范单位 mg/dL；mmol/L 的血糖乘 18.016，TG 乘 88.57；mg/L 均乘 0.1。
  采用仓库分子量约定 180.16 和 885.7，与 schema/units.json 一起检查；这些是实验室单位换算，不是论文回归常数。
- 血糖 10–1500 mg/dL、TG 5–10000 mg/dL 是宽松的软件误填拦截范围，并非健康范围或研究验证范围。
- 不提供空腹状态标记的数值文件，调用助手必须先确认同次空腹采样。程序不能从浓度反推出是否空腹。
- 年龄可选，超出 18–65 岁只提示外推；性别不改变结果。慢性病及妊娠排除条件在报告明确写出，不从化验值推断。
- `tyg_index` 连续数值；`interpretation_status=scale_unresolved_no_classification`。
  `levers.json` 给出每 mg/dL 的局部偏导数 `1/x`，以及单项/多项目标值的代入变化。
- 目标值仅在用户提供时计算；不生成理想值、不优化药物、不推断因果效果。
- 缺项、错单位、超范围、非有限数值、无法读取文件等退出 3，写 `problems.json`，不保留旧结果。
- 不读取其他 TyG 研究的切点，不实现 HOMA-IR，不从敏感度或特异度生成个人概率。
