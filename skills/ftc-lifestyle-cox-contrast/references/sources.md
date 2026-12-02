# 来源与可行性审计

核对日期：2026-12-03。用户说明此机无图书馆缓存目录；没有复制任何缓存全文或附件进仓库。

1. [Springer文章全文](https://link.springer.com/article/10.1007/s11357-026-02422-5)：已读全文、Methods、Results、Data availability、Competing interests及参考文献。读取公开HTML，不依赖浏览器登录。页面只列一个Supplementary Material File 1。
2. [正文Table 1](https://link.springer.com/article/10.1007/s11357-026-02422-5/tables/1)、[Table 2](https://link.springer.com/article/10.1007/s11357-026-02422-5/tables/2)、[Table 3](https://link.springer.com/article/10.1007/s11357-026-02422-5/tables/3)：独立表页已通过公开HTML读取；确认样本、主模型与C-index表。检索工具对独立表页报错后，普通HTTP访问成功。
3. [Supplementary Material File 1，DOCX](https://static-content.springer.com/esm/art%3A10.1007%2Fs11357-026-02422-5/MediaObjects/11357_2026_2422_MOESM1_ESM.docx)：已下载至临时目录，读取全部XML文本和表格，查看16张内嵌图。含Supplementary methods（页4–9）、results（页10–12）、Tables S1–S22（页13–32）、Figures S1–S16（页33–47）及参考文献（页48起）。没有其他未下载的期刊补充文件。
4. [Edinburgh DataShare，上游Timmers GWAS](https://datashare.ed.ac.uk/handle/10283/3209)：已读数据页面、README.txt，并流式打开 `lifegen_phase2_bothpl_alldr_2017_09_18.tsv.gz` 的表头与前两行。不是全量下载或全量检验。表头为rsid、snpid、chr、pos、a1、a0、n、freq1、beta1、se、p、direction、info、freq_se、min_freq1、max_freq1。README定义beta1为遗传效应的log hazard protection ratio。该数据与S12无遗传项模型计算无关，未纳入技能。
5. 原文Data availability说明FTC个体资料不公开，须向THL Biobank申请；[研究者入口](https://thl.fi/en/research-and-development/thl-biobank/for-researchers)在检索工具中无法打开。没有声称读取或验证个体数据。本研究没有列出GitHub、Zenodo或OSF分析代码/数据发行；包版本和软件官网不是本研究成品系数文件。

## 附件表格目录与列

| 表 | 核对的列及内容 |
|---|---|
| S1 | 男女Mean(SD)、IQR、N及n/%，性别描述统计 |
| S2、S3 | Models 1–8、Events/participants、各项HR(95%CI)，分性别含PLS模型 |
| S4 | All/Males/Female的χ²(min–max)、df、p(min–max)，比例危险假设检验 |
| S5、S6 | Variable、C-index without the variable(SE)、ΔC-index |
| S7 | Variables associated with PLS、Beta coefficient、Standard error、P；标准化线性混合模型 |
| S8 | All/Males/Females的Mean(SD)、IQR、n/%，完整病例描述 |
| S9 | Models 1–9 HR(95%CI)、Events/participants，完整病例全样本 |
| S10、S11 | Models 1–8 HR(95%CI)、Events/participants，完整病例分性别 |
| S12 | Models 1–8 HR(95%CI)、Events/participants；只用Model 8全部固定效应，脚注随机截距保留且遗传PC排除 |
| S13 | Variable、Yes(%)、No(%)，16项疾病史 |
| S14 | Type of medication及五档用药天数n(%) |
| S15 | Models 1–9 HR(95%CI)、Events/participants，疾病与药物史调整 |
| S16 | Variable、Mean(SD)、IQR、N、n/%，自然死因样本 |
| S17 | Models 1–9 HR(95%CI)、Events/participants，自然死因模型 |
| S18–S20 | 吸烟类别间的转移计数、行百分比、Total |
| S21 | Variable、Models 1–5 HR(95%CI)，APOE、FOXO3及PLS |
| S22 | Model、Variables、C-index(SE)、ΔC-index |

补充图S1/S2为分布图，S3/S4为分性别Kaplan–Meier曲线，S5–S16为Schoenfeld残差图；没有S12多因素个人预测注释或可用于绝对风险的基线生存表。

## 冻结与许可

`references/s12-model8.csv`是对补充表S12 Model 8的手工转录，term改为程序键名，保留HR和CI三位小数，Never的CI留空。运行系数在 `scripts/presets.py`，测试检查两者一致；CI仅保留溯源，不合成为个人不确定区间。

文章声明CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）。署名Tynkkynen等，来源DOI及附件链接如上；转录后的文件散列在skill.json。没有把原始DOCX、全文或GWAS数据装入仓库。
