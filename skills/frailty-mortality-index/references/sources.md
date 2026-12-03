# 资料审计（2026-12-04）

用户说明本机无浙大缓存目录；直接获取出版社公开全文，未把缓存或整份论文/数据拷入仓库。临时获取文件留在/tmp。

文章与全文：[Nature文章页](https://www.nature.com/articles/s41467-026-75176-5)、同页PDF、图1c原图、[表1](https://www.nature.com/articles/s41467-026-75176-5/tables/1)。Methods中检查了FMI、SF-12、CCI、住院史、体能测试和数据/代码可用性。Europe PMC API核实PMID 42420265及research-article出版类型。

下列六个附件均已下载并打开：PDF提取全文，两个XLSX用ZIP/XML读取全部工作表和单元格，逐项核对标题与列名。

| 材料 | 内容与所查列 | SHA-256 |
|---|---|---|
| [MOESM1](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM1_ESM.pdf) | Supplementary Information：Supplementary Figures 1–7，功能分布、敏感性分析、菌种/丁酸潜能及探索性机器学习图；无个人八输入计算例子。 | `0de71b01e258a5c7de8a92c1c5b2bd6b421d0abf2419d57919f119824e45afec` |
| [MOESM2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM2_ESM.pdf) | Description of Additional Supplementary Files：逐项描述Supplementary Data 1–13，定义调整变量及统计量。 | `fa0cce8908f576d71d6ccb338211fa6bd0e8cb22d47741bea05974847672a433` |
| [MOESM3](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM3_ESM.xlsx) | Supplementary Data：Overview及Table 1–13；表1–4为菌种、Prevalence、FMI Beta/Coefficient、CI、P、Bonferroni/FDR及分类信息；表5/7为功能、CCI、PCS等Beta和CI；表6/8为死亡/髋骨折/跌倒HR和CI；表9为GMM、log(fold change)、Spearman_rho、HR、CI、P/q；表10/11为butyrate pathways的Beta、CI、P/FDR；表12为pathway HR、CI、P；表13为两队列功能Beta、死亡HR、CI和P。这些系数不是八项FMI建模系数。 | `948848852c10aba3528572df7659d3b4d2c27aa48d020e6e4a2f6f708876cb01` |
| [MOESM4](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM4_ESM.pdf) | Reporting Summary：研究设计、样本、排除、种群、复制及分析软件，未给住院史回溯窗口或FMI转换参数。 | `299ad1f38036e4c94e8e91231fab4988db08fa06fc47ed227423e2786a887357` |
| [MOESM5](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM5_ESM.pdf) | Transparent Peer Review file：审稿意见与作者回复；强调FMI是composite research index、内部LOOCV及公开元数据；无计算示例。 | `d67af390be2c8cff14a31c21cee18f6210ec73da8ff1865664cd851374c80fe3` |
| [MOESM6](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75176-5/MediaObjects/41467_2026_75176_MOESM6_ESM.xlsx) | Source Data：Fig.1c列Outcome/N/Events/FMI_group/HR/CI/P-value；Fig.2a、Supplementary Fig.2a/3a为ID_anon、PC1/PC2及Group；Fig.2b和Supplementary Fig.2b为Variable/Domains/R2/P；Fig.2c/2f、Fig.3/4/5c/6及Supplementary Fig.4/5为关联结果（Beta/HR、CI、P/FDR）。Fig.2d/e、2g、5a/b转引表1/补充表；Supplementary Fig.1只有Restricted data access；Supplementary Fig.6/7只有qualitative data说明。 | `e64911b52a3527989cdb27c0cd606a33a243d745a417bb64c9fbd0d850adc95a` |

## 代码和数据

- [Zenodo概念DOI](https://doi.org/10.5281/zenodo.20489791)及[发行版20489792](https://zenodo.org/records/20489792)：直接页面/API受限，Jina读取公开发行说明，定位Github FMI标签。已克隆并逐个读[SUPERB-Frailty-Mortality-Index](https://github.com/marinavilargeraldi/SUPERB-Frailty-Mortality-Index/tree/FMI)，提交`af0b15f8f4e53aa321cf54a34685f742a76270cd`：README.md、Regression analysis、Survival analysis、Microbiome diversity analysis。只含分析模板，未包含FMI计算或训练后模型。
- [Figshare SUPERB Repository Dataset](https://doi.org/10.6084/m9.figshare.32566659)：直接API及二进制下载返回403，通过Jina读取公开API及SUPERB_repository_dataset.xlsx（文件65241807）的表格文本。全部公开列为ID_anon、Age、Gender、FMI，没有其余七项配对输入；没有声称二进制下载成功。
- [ENA PRJEB110772](https://www.ebi.ac.uk/ena/browser/view/PRJEB110772)：访问公开条目页，内容为原始宏基因组测序资源；未下载测序reads，它们不是FMI八项临床输入。
- [NODE OEP001391](https://www.biosino.org/node/project/detail/OEP001391)：直接访问返回403，未读到原始记录，不能声称检查过内部文件。正文明确此为中国队列序列数据，并明确该队列缺少计算FMI需要的住院史、心理QoL、CCI；不将该不可读页面当作缺参数的证据。
- 正文另引用[metadeconfoundR](https://github.com/TillBirkner/metadeconfoundR)用于批次/混杂分析；本机临时克隆可读，属于通用菌群分析工具，不是本文FMI构建代码。

材料没有提供完整个人计算示例。验证缺口和限定范围见contract.md；未拟合公开FMI数值来生成新的中心化常数，未重建四分位阈值。
