# 材料核查记录

核查日期：2026-12-03。用户未提供可用的浙江大学订阅缓存路径；没有复制图书馆缓存入仓库。全文、补充 PDF、克隆代码和完整数据临时存于仓库之外。

- [Springer 期刊页](https://link.springer.com/article/10.1007/s11357-021-00480-5)：读到题名、卷期、方法论文分类、利益冲突、数据与代码声明和唯一补充文件入口，正文在该页为订阅预览。
- [PMC 完整正文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8602613/)：网页工具遭验证页，但直接公开 HTTP 请求取得全文，已读正文、公式、所有表与图注。Europe PMC fullTextXML 请求超时，不以该失败推断全文不可用。
- [Supplementary file1](https://static-content.springer.com/esm/art%3A10.1007%2Fs11357-021-00480-5/MediaObjects/11357_2021_480_MOESM1_ESM.pdf)：18 页，完整下载并阅读；SHA-256 `d18d417c4b285e0a9475f34606929647a167c8098c01b5d3289e2490969b11d1`。期刊与 PMC 仅列出这一补充文件，无另列未下载补充文件。
- [作者仓库](https://github.com/dayoonkwon/BioAge)：已克隆，固定提交 `b1f9fc02f086cd4aa74185f2335ab1366082e7fe`。阅读 README、R/phenoage_calc.R、R/phenoage_nhanes.R、R/kdm_calc.R、R/kdm_nhanes.R、R/hd_calc.R、R/hd_nhanes.R、数据处理脚本相关部分、vignettes/examples.Rmd、BioAge_0.1.0.pdf 与 NHANES_Codebook.pdf。data-raw/NHANES_Codebook.docx 另作同名源文档核查。
- [NHANES 官方数据入口](https://wwwn.cdc.gov/nchs/nhanes/Default.aspx)：已打开。作者随包发布三个清理后的数据文件，均成功解码、核对列名及数据规模：NHANES3 18,825×89；NHANES4 55,081×89；NHANES3_HDTrain 2,993×89。这是发布数据表大小，不是论文各模型的实际分析 n。
- [CALERIE 数据入口](https://calerie.duke.edu/samples-data-access-and-analysis)：网页工具失败，公开 HTTP 返回 Service unavailable。未取得 CALERIE 个体数据，没有声称复现试验结果；该入口不是本固定基准评分所需依赖。

## 表格定位与列名

| 材料 | PDF 页码 | 内容与列 |
| --- | --- | --- |
| 图 S1.1 / S1.2 | 2–3 | NHANES IV 年龄散点及方法间相关矩阵；没有个人全套输入 |
| 表 S1.1 | 4–5 | Original / CALERIE Original / V1 / V2 下的 KDM、PhenoAge、HD(log)，各亚组 n、BA Hazard Ratio (95% CI) |
| 表 S1.2 | 6–8 | 同样方法分列；SRH、ADL、Walk speed、Grip strength 的 b (95% CI) |
| 表 S1.3 | 9–10 | 同样方法分列；Education、Annual income、Poverty ratio 的 b (95% CI) |
| 图 S2.1 / S2.2 / S2.3 | 11–13 | CALERIE 年龄、方法相关及随访组均值图 |
| 表 S2.1 A | 14 | Biomarkers、CALERIE Original、V1、V2；X 表示纳入，并列 NHANES IV/CALERIE 的年龄相关 |
| 表 S2.1 B | 15 | V2 指标的 NHANES III / CALERIE baseline 相关矩阵；没有各指标 SD 或完整拟合权重 |
| 表 S2.2 | 16 | Biomarker set、n、Mean、SD |
| 表 S2.3 | 17 | Biomarker Set、组别、b、[95% CI]、p value、n |

## 冻结来源校验

| 源文件 | SHA-256 |
| --- | --- |
| R/phenoage_calc.R | 4d5170403ff96c5b1ad008bd45983cefe7b2219be06e54aa25bb10b29c3c7734 |
| data-raw/nhanes_all.R | d5c9c8082c8f55cc5d153772b04f460c635c492405e92ef1bb53216c41e5d92c |
| data/NHANES3.rda | c1b940fc9614add6effaa3ea6d189677c5cd8532f46be79284dce695ae3e0b92 |
| data/NHANES4.rda | de407b8bae125d07eefe383b8c08d558ef74d46f39f6ed563518e312cf564b46 |
| data/NHANES3_HDTrain.rda | a547c7e45c4fc9c70e61cd8b09fbe7ac65f2bf810151d9244f09769335b44548 |

`tests/upstream_examples.json` 是 NHANES3 完整案例六行的指定列摘录；期望值直接保留原 `phenoage0`，未重算。仅数据摘录进入技能，不携带完整训练队列。BioAge 上游标为 GPL-3，随附 `references/BioAge-LICENSE.md`；出处和提交固定于 skill.json 的 data_files。
