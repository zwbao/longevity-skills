# 来源审计（2026-12-03）

Heimler SR 等，The blood proteome predicts the impact of circulating factors on
age-related mitochondrial health，npj Aging 12:158（2026）。同行评审期刊文章；
引用卷期年2026，不使用同题预印本替代期刊材料。

| 已打开的材料 | URL或版本 | 读取结果 |
|---|---|---|
| 期刊全文HTML | https://www.nature.com/articles/s41514-026-00449-8 | 全文、Methods、数据可用性、利益冲突与两个补充材料链接 |
| 期刊全文PDF | https://www.nature.com/articles/s41514-026-00449-8.pdf | 表2第5页；图4第4页；Methods第6–7页；期刊卷期及许可 |
| PMC全文 | https://pmc.ncbi.nlm.nih.gov/articles/PMC13759516/ | 全文和正文表1–4，含Sex (Male)项 |
| PubMed记录 | https://pubmed.ncbi.nlm.nih.gov/43020836/ | 作者、2026年、卷12期1文章158及期刊文章类型 |
| 正文表2页面 | https://www.nature.com/articles/s41514-026-00449-8/tables/2 | 25蛋白、截距、男性项及脚注 |
| Heimler et al_Supplemental Figures and Tables | https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00449-8/MediaObjects/41514_2026_449_MOESM1_ESM.pdf | 1页，补充图1和补充表1，文字及图形均已读取 |
| Supplementary Data 1 | https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00449-8/MediaObjects/41514_2026_449_MOESM2_ESM.xlsx | 全部三个工作表解析，没有额外隐藏工作表、患者预测值或说明性批注 |
| eNetXplorer | https://github.com/juliancandia/eNetXplorer ，commit 2d4e9527330ae3d5a5c6143add4656e09bf987bb | 已克隆，查README、R源码及数据/示例清单；通用包，没有MitoAge、GESTALT、Heimler、sex01专用文件 |

论文方法指定eNetXplorer 1.1.3；本次审计的仓库HEAD仅用于确认公开内容，
不将其当成作者拟合对象或独立验证器。文章Data availability说明数据在正文/补充材料，
额外数据可能应请求提供；没有另列Zenodo、OSF或MitoAge专用代码/数据仓库。

## 工作表与列

- Univariate Results：1305数据行；SeqId, SomaId, Target, UniProt, EntrezGeneID,
  EntrezGeneSymbol, beta_coefficient, std_error, p_value, logp, fdr, Organism,
  Units, Type, Dilution。
- eNetXplorer Results：1306数据行（包括sex01）；SeqId, SomaId, Target, UniProt,
  EntrezGeneID, EntrezGeneSymbol, Coefficient, p_Value, Organism, Units, Type, Dilution。
- MitoAge：27数据行（25蛋白、Intercept、sex01）；SeqId, SomaId, Target, UniProt,
  EntrezGeneID, EntrezGeneSymbol, Weight, Organism, Units, Type, Dilution。

仅MitoAge的Weight列供计算。Units列RFU描述原始检测读数，Methods说明随后采用
自然对数；CSV保留该原始注释，运行时输入则明确标为自然对数数值。Dilution是
平台注释，不当作额外乘数施加于蛋白输入。

## 文件校验与提取

原始下载文件仅留于工作区之外的临时目录，没有将全文或完整补充材料复制入仓库。

| 文件 | SHA-256 |
|---|---|
| 41514_2026_449_MOESM2_ESM.xlsx | 638a1d5d135afa6c30ec879ab35c9017ea2a4b4911daeb746b26b1b38c526ec3 |
| 41514_2026_449_MOESM1_ESM.pdf | 7108db2708301f6675e77d00b1c69f9c64362900f24ab02912eddf04ab5c4b70 |
| s41514-026-00449-8.pdf | af6bb3ff48bfeb3d42b73012908a1f1f556c4fa2f4fc1231d3977160db6f87ae |

用Python标准库zipfile/ElementTree读取XLSX的workbook关系、sharedStrings及每张
worksheet，将MitoAge A1:K28转存为data/coefficients.csv，保留数值单元格的XML
文本精度和原列顺序。脚本从该CSV读取常数；没有由结果反求权重。

提取数据归属Heimler等（2026），按论文[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
署名使用。改动仅为选取MitoAge工作表并转为CSV，新增中文解释和输入键名，未改动权重。
