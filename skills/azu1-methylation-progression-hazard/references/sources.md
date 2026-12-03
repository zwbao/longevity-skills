# 材料访问与列名审计

核查日期：2026-12-04。本机没有用户所述图书馆缓存；未复制任何缓存文件到仓库。
出版商页面由原 BMC URL 跳转到 Springer Nature Link；普通 HTTP 成功取得全文。
web-access CDP 前置检查连接超时，因此使用该技能允许的公开 HTTP 获取路径，无需登录浏览器。

## 已打开的正文、补充与代码

- [出版商正文](https://link.springer.com/article/10.1186/s13073-026-01698-8)：完整 Methods、Results、Discussion、Data availability、参考文献和利益冲突。
- [Europe PMC 全文 XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13505181/fullTextXML)：同一篇正式发表论文；PMID 42304519，卷 18、文章 126、2026。
- [表 3](https://link.springer.com/article/10.1186/s13073-026-01698-8/tables/3) 及其原始 PNG：列名 Model Term、Coefficient、HR (95% CI)、P-value；已目视逐项核对。其他正文表 1/2 的发现结果也在 S4/S5 中。
- [Additional file 1](https://static-content.springer.com/esm/art%3A10.1186%2Fs13073-026-01698-8/MediaObjects/13073_2026_1698_MOESM1_ESM.xlsx)：实际下载并打开全部 23 个工作表，解析所有单元格，相关内容逐行核对；不是只读文件名。
- [Additional file 2](https://static-content.springer.com/esm/art%3A10.1186%2Fs13073-026-01698-8/MediaObjects/13073_2026_1698_MOESM2_ESM.pdf)：实际下载，读取全部四页的图及说明；图 S4 另渲染为图片目视核对。没有额外 Appendix 或 eMethods 链接。
- [作者仓库](https://github.com/TransBioInfoLab/AD-aging-brain-samples-analysis)：已克隆，审查 README、文件清单与预处理/脑血关联/ADNI 相关 Rmd。冻结核查提交 `f40145fc73a05a651f88e3beadc7d611243c8c59`。未发现 Zenodo 或 OSF 发布链接。

下载正文、xlsx、PDF、图片及代码留在仓库外临时目录；本技能只存数值转录和审计文字。

## 数据入口与访问限制

已访问正文点名的数据入口：ADNI 官网、Synapse ROSMAP syn3157275、GEO GSE197305 / GSE59685 / GSE134379 / GSE105109、GWAS Catalog GCST90027158、MIAMI-AD 以及正文的 GoDMC downloads URL。
ADNI 官网可读并提供 IDA 数据访问入口；一个猜测的 /data-samples/access-data/ 路径返回 404，已回到官网实际链接。ADNI 个体数据需申请，本次未下载。
Synapse 返回应用入口，未取得受控样本。GEO 四个页面普通 HTTP 均返回浏览器检查页，未把它们写成已取得队列数据。
GWAS 目录页面可读；MIAMI-AD 返回交互应用入口；GoDMC 下载列表可读。它们用于发现/注释背景，不提供本个人模型需要的其他权重。
这些队列没有被重新训练或完整下载；表 3 的全部六项系数和尺度已独立公布，不需要从个体数据推算常数。
作者代码中的 `ADNI_all_sample_cn_mci_baseline_surv.rds` 和 `cox_full_results_df_all_cpgs.csv` 没有提交在仓库中。
因此没有声称重跑作者的队列分析，也没有假设未能访问的文件为空。

## 补充表标题和表头原文

以下按工作表记录印出的标题和表头；多层/合并表头以换行保留。空白单元格省略，数值不是新增参数。

### Table S1

Table S1. Cohorts and analytic samples used in this study. This table summarizes the datasets included in the primary discovery, secondary, and validation analyses, including tissue or sample type, data accession or source, sample size after quality control, inclusion and exclusion criteria, and analyses performed. ROSMAP and BDR prefrontal cortex samples were used for the primary aging EWAS, DMR analysis, and meta-analysis. ROSMAP samples were also used for cortical epigenetic age acceleration analysis. Independent cerebellum datasets were used to evaluate cerebellar epigenetic age acceleration. The London cohort was used for brain–blood DNAm correlation analysis, and ADNI was used for out-of-sample validation of candidate CpGs using Cox regression models. Abbreviations: ADNI, Alzheimer’s Disease Neuroimaging Initiative; BDR, Brains for Dementia Research; DNAm, DNA methylation; DMR, differentially methylated region; EWAS, epigenome-wide association study; GEO, Gene Expression Omnibus; PMI, postmortem interval; QC, quality control; ROSMAP, Religious Orders Study and Rush Memory and Aging Project.

Cohort/dataset | Tissue/sample type | Accession | Sample size after QC | Inclusion/exclusion criteria | Analysis performed


### Table S2

Table S2 Characteristics of the subjects and brain samples included in this study. 

ROSMAP | BDR

Sample size, N | 141 | 191


### Table S3

Table S3 Quality control (QC) information on pre-processing of DNA methylation samples and probes.

Number of probes or Samples at each QC step

ROSMAP | BDR

syn3157275 | GSE197305


### Table S4

Table S4 A total of 3264 differentially methylated CpGs were significantly associated with the age at death at 5% FDR and with concordant direction of association in the meta-analysis of ROSMAP and BDR cohorts. For each CpG, annotations include the location of the CpG (chr, position), nearby genes based on GREAT (GREAT_annotation) and Illumina gene annotations (UCSC_RefGene_Accession, UCSC_RefGene_Name), the type of associated genomic feature (UCSC_RefGene_Group), location with respect to CpG islands (Relation_to_Island), and chromatin states (state). Meta-analysis results include estimated effect size (estimate), where CpGs that are hyper-methylated in aging have positive values; standard error of the estimates (se); direction of effects in individual cohorts of ROSMAP and BDR (direction), where + indicates hyper-methylation in aging and - indicates hypo-methylation in aging in an individual cohort; the final meta-analysis p-value (pValue), and false discovery rate (fdr). Analysis results for individual cohorts include estimated effect size (estimate), standard error (stdErr) and p-value (pValue) for each cohort. In GREAT annotation, the numbers in parentheses indicate distance from the TSS.

Annotations | Meta-alysis results  | ROSMAP cohort | BDR cohort

CpG | chr | position | GREAT_annotation | UCSC_RefGene | UCSC_RefGene_Group | Relation_to_Island | chromatin_state | estimate | stdErr | pValue | direction | fdr | estimate | stdErr | pValue | fdr | estimate | stdErr | pValue | fdr


### Table S5

Table S5 A total of 69 DMRs were significantly associated with age at death, which were identified by both comb-p (at 5% Sidak adjusted p-value) and coMethDMR (at 5% FDR) methods in meta-analysis of two brain samples cohorts (ROSMAP, BDR). In GREAT annotation, the numbers in parentheses indicate distance from the TSS.

comb-p analysis results | Annotations | coMethDMR meta-analysis of regions | ROSMAP cohort | BDR cohort

DMR | nProbes | pValue | Sidak-P | direction_CpGs | combp_probes | GREAT_annotation | UCSC_RefGene_Group | UCSC_RefGene_Name | Relation_to_Island | state | Region | estimate | stdErr | pValue | FDR | direction_cohort | coMethRegion | nCpGs | estimate | stdErr | pValue | coMethRegion | nCpGs | estimate | stdErr | pValue


### Table S6

Table S6   Enrichment analysis of 3264 aging-associated CpGs and 69 aging-associated DMRs identified in meta-analysis in varios genomic features. A two-sided Fisher’s exact test was used to determine over- or under-representation of the significant CpGs or regions in each type of genomic feature. Shown is the type of genomic feature (Feature), odds ratio that compares the odds that a significant CpG (or DMR) is mapped to a particular type of genomic feature with the odds that a background CpG (or DMR) is associated with the particular type of genomic feature (OR), and p-value from Fisher’s exact test (p-value). Bold text indicates significant enrichment results. Highlights in pink (or blue) colors indicate significant enrichment (or depletion) in aging or AD neuropathology. Because a total of 26 genomic features (11 genomic locations and 15 chromatin states), we considered P-values less than 1.92 × 10-3 to be statistically significant. For features with significant enrichment of both aging and AD neuropathology-associated DNAm, the last column indicates if the direction of enrichment in aging and AD neuropathology are the same (Y = Yes, N = No) The enrichment analysis results in AD neuropathology were obtained from Zhang et al. (2020) (PMID: 33257653)

hyper-methylated differences in aging | hyper-methylated differences in AD | Same direction of enrichment in aging and AD neuropathology

Feature | DMR | CpG | DMR | CpG

p-value | OR | p-value | OR | Feature | p-value | OR | p-value | OR


### Table S7

Table S7 Counts and frequencies in contingency tables associated with enrichment analysis of CpGs and DMRs in various genomic features. 

Significant hyper-methylated CpGs  | Significant hyper-methylated DMRs 

counts | percent | table counts | counts | percent | table counts

features | foreground | background | foreground | background | p_value | odds_ratio | a | b | c | d | features | foreground | background | foreground | background | p_value | odds_ratio | a | b | c | d


### Table S8

Table S8   Enrichment analysis of  3264 aging-associated CpGs and 69 aging-associated DMRs in different types of chromatin states. A two-sided Fisher’s exact test was used to determine over- or under-representation of the significant CpGs or regions in each type of chromatin state. Shown is the type of chromatin state (Feature), odds ratio that compares the odds that a significant CpG (or DMR) is mapped to a particular type of chromatin state with the odds that a background CpG (or DMR) is associated with the particular type of chromatin state (OR), and p-value from Fisher’s exact test (p-value). Bold text indicates significant enrichment results. Highlights in pink (or blue) colors indicate enrichment (or depletion) in aging or AD. Because a total of 26 genomic features (11 genomic locations and 15 chromatin states), we considered P-values less than 1.92 × 10-3 to be statistically significant. For features with significant enrichment of both aging and AD-associated DNAm, the last column indicates if the direction of enrichment in aging and AD are the same (Y = Yes, N = No) The enrichment analysis results in AD were obtained from Zhang et al. (2020) (PMID: 33257653)

hyper-methylated differences in aging | hyper-methylated differences in AD

Feature | DMR | CpG | DMR | CpG | Same direction of enrichment in aging and AD

p-value | OR | p-value | OR | Feature | p-value | OR | p-value | OR


### Table S9

Table S9 Counts and frequencies in contingency tables associated with enrichment analysis of CpGs and DMRs in various chromatin states. 

Significant hyper-methylated CpGs  | Significant hyper-methylated DMRs 

counts | percent | table counts | counts | percent | table counts

features | foreground | background | foreground | background | p_value | odds_ratio | a | b | c | d | features | foreground | background | foreground | background | p_value | odds_ratio | a | b | c | d


### Table S10

Table S10   Enrichment of aging-associated DNAm differences (CpGs located at 3264 significant individual CpGs and 69 DMRs) in binding sites of transcription factors and chromatin proteins assayed by ENCODE project. This analysis was performed using LOLA (Locus Overlap Analysis) software. Annotations include the antibody for the protein (Antibody), cell type for the ChIPseq experiment (CellType), Description, and name of the file from ENCODE database used for analysis. Results include the odds ratio (OR), p-value from Fisher’s exact test (pValue), and false discovery rate (FDR). Highlighted in peach color are cell types relevant to central nervous system (CNS). 

Antibody | CellType | Description | Relevance to CNS | FileName | Collection | Significant CpGs and DMRs | Hypermethylated CpGs and DMRs | Hypomethylated CpGs and DMRs

OR | pValue | FDR | OR | pValue | FDR | OR | pValue | FDR


### Table S11

Table S11 Gene set enrichment analysis of significant methylation differences associated with aging identified in meta-analysis, using Wallenius’ noncentral hypergeometric test (as implemented in missMethyl R package) which adjusted for different number of CpGs associated with each gene.

Gene_Set | Ontology | Term | Gene_Count | DE | DE_genes | pValue | FDR | Embryonic Development


### Table S12

Table S12 CpGs associated with both chronological age and AD Braak stage. The AD Braak stage-associated CpGs were obtained from Supplementary Data 2 of Zhang et al. (2020) (PMID: 33257653)

CpG | Association with chronological age | Association with AD Braak stage | Annotations

Estimate | StdErr | pValue | FDR | Direction | Estimate | StdErr | pValue | FDR | Direction | chr | position | GREAT_annotation | UCSC_RefGene_Name | UCSC_RefGene_Group | Relation_to_Island | chromatin_state


### Table S13

Table S13 Differentially methylated regions (DMRs) associated with both chronological age and AD Braak stage. The AD Braak stage-associated DMRs were obtained from Supplementary Data 2 of Zhang et al. (2020) (PMID: 33257653)

Aging-associated DMR | Overlapped AD-associated DMR | Association with chronological age | Association with AD Braak stage | Annotation

Estimate | StdErr | pValue | FDR | Direction | Estimate | StdErr | pValue | FDR | Direction | GREAT_annotation | UCSC_RefGene_Name | UCSC_RefGene_Group | Relation_to_Island | chromatin_state


### Table S14

Table S14 CpGs associated with both chronological age and AD Braak stage (from matched samples analysis). The AD Braak stage-associated CpGs were obtained from Supplementary Data 6 of Zhang et al. (2020) (PMID: 33257653)

CpG | Association with chronological age | Association with AD Braak stage | Annotations

Estimate | StdErr | pValue | FDR | Direction | Estimate | StdErr | pValue | FDR | Direction | chr | position | GREAT_annotation | UCSC_RefGene_Name | UCSC_RefGene_Group | Relation_to_Island | chromatin_state


### Table S15

Table S15 Differentially methylated regions (DMRs) associated with both chronological age and AD Braak stage. The AD Braak stage-associated DMRs were obtained in age- sex- matched analysis, from Supplementary Data 7 of Zhang et al. (2020) (PMID: 33257653)

Aging-associated DMR | Overlapped AD-associated DMR | Association with chronological age | Association with AD Braak stage | Annotation

Estimate | StdErr | pValue | FDR | Direction | Estimate | StdErr | pValue | FDR | Direction | GREAT_annotation | UCSC_RefGene_Name | UCSC_RefGene_Group | Relation_to_Island | chromatin_state


### Table S16

Table S16 A total of 31,617 CpG brain mQTL pairs were significant in brain sample analyses. The brain mQTLs were obtained from the Brain xQTL database. We searched for mQTLs for CpGs mapped to the 3264 aging-associated CpGs (Supplementary Table 3), and 335 CpGs located in the 69 aging-associated DMRs (Supplementary Table 4) in brain sample analysis. 

Annotations for CpGs | Annotations for SNPs | Brain mQTLs

CpG-SNP | CpG | UCSC_RefGene_Group | UCSC_RefGene_Name | Relation_to_Island | Chr | Position | SNP | SNPid | cpg_SNP_distance | beta_a1 | se | pval | allele1 | allele2


### Table S17

Table S17 A total of 169 brain mQTLs overlapped with the genetic variants reaching P<10-5 in Bellenguez et al. (2022)(PMID: 35379992), for which genomewide summary statistics were obtained from the European Bioinformatics Institute GWAS Catalog (https://www.ebi.ac.uk/gwas/) under accession no. GCST90027158. The mQTLs were obtained from the Brain xQTL database (PMID: 28869584). 

CpG-SNP | SNP (brain mQTL) | Variant_ID | Annotations for CpGs | Annotations for SNPs | Bellenguez et al. (2022) GWAS

CpG | UCSC_RefGene_Group | UCSC_RefGene_Name | Relation_to_Island | Chr | Position | Chr | Pos | SNP | SNPid | gene (SNP-gene distance) | CpG_SNP_distance | beta | standard_error | p_value


### Table S18

Table S18   Bayesian co-localization of association signals from ADRD meta-analysis (Bellenguez et al. 2022 PMID: 35379992) and Brain xQTL study (Ng et al. 2017 PMID: 28869584) identified 4 genomic regions that included a single causal variant common to both traits (i.e. ADRD status and DNA methylation levels). Shown are genomic region that contains the mQTLs associated with the CpG and reaching suggestive genome-wide significance (P<10-5) (Region), CpG and annotations (Chr, Pos, UCSC_RefGene_Name), number of mQTLs and significant SNPs in the region (nsnps), estimated posterior probabilities for each of the co-localization hypotheses tested (PP0, PP1, PP2, PP3, PP4; Methods). In particular, PP3 quantifies support for the hypothesis of co-localization of two independent SNPs associated with the two traits, and PP4 quantifies support for the hypothesis of co-localization of one shared SNP associated with both traits. For each genomic region, the SNP with the highest estimated posterior probability for being the true causal variant for both traits is shown (Best causal SNP), the p-value for association of the best casual SNP with ADRD in Bellenguez et al. (2022) (GWAS.pval) and the p-value for association of the best casual SNP with CpG methylation (mQTL.pval).

Annotations for CpG | co-localization analysis results | distance.CpG.causalSNP | GWAS meta-analysis | Brain xQTL study

Region | CpG | Chr | Pos | CpG.UCSC_RefGene_Name | nsnps | PP0 | PP1 | PP2 | PP3 | PP4 | PP3 + PP4 | PP4/PP3 | Best Causal SNP | GWAS.pval | GWAS.SNP | mQTL.pval | mQTL.SNP


### Table S19

Table S19 CpGs with significant brain-to-blood DNA methylation level correlations, computed using London cohort samples (PMID: 26457534) 

CpG | Brain-to-blood DNAm correlations (using residuals) | Annotations | Meta-analysis of ROSMAP and BDR datasets

spearman_cor | pVal | fdr | Chr | position | GREAT_annotation | UCSC_RefGene_Group | UCSC_RefGene_Name | Relation_to_Island | chromatin_state | estimate | se | pVal.fixed | fdr | direction


### Table S20

Table S20 Comparison with previously published studies in Alzheimer's disease showed 325 (97.3%) out of the 334 CpGs with concordant changes in aging and AD had a nominal significant P-value in previous studies, with consistent directions of change.  In GREAT annotation, the numbers in parentheses indicate the distance from the TSS. The results in previous AD studies were obtained from the MIAMI-AD database (miami-ad.org). 

CpG | Annotations | Aging meta-alysis from this study | Alzheimer's disease analyses results from previous studies

chr | position | GREAT_annotation | estimate | stdErr | pValue | Direction | dataset | cohort | phenotype | sex_specific | statistics | direction | statistics_value | pValue | Description | Author | Year | PMID


### Table S21

Table S21 Comparison with previously published studies in Alzheimer's disease showed all 15 DMRs with concordant changes in aging and AD included at least one CpG with a nominal significant P-value in previous studies, with consistent directions of change.  In GREAT annotation, the numbers in parentheses indicate the distance from the TSS. The results in previous AD studies were obtained from the MIAMI-AD database (miami-ad.org). 

DMR | CpG | Annotations | Aging meta-alysis results from this study | Results from previous AD studies

chr | position | GREAT_annotation | estimate | stdErr | pValue | Direction | dataset | cohort | phenotype | sex_specific | statistics | direction | statistics_value | pValue | Description | Author | Year | PMID


### Table S22

Table S22 Characteristics of the participants in the ADNI included in out-of-sample validation analysis. 

ADNI subjects at baseline (validation dataset)

Characteristics | All  | CU | MCI


### Table S23

Table S23 DNA methylation at cg10752406 was significantly associated with both aging and AD, and showed a significant association with AD progression in the validation analysis using the external ADNI dataset. In the validation analysis, the pValue was computed from the model: Surv (Conversion event, follow-up time) ~ cpg.beta.value + age + sex + APOE ε4 status + years of education + baseline MMSE where events included conversions from CU to MCI or AD, and from MCI to AD. CU: cognitively unimpaired, MCI: mild cognitive impairment, AD: Alzheimer's disease

Results | cg10752406

(1) DNAm vs. AD progression: validation analysis

## 补充图实际内容

S1：基于三种细胞比例的 BDR k-means 分组，非个人预测公式。
S2：匹配分析中衰老与 AD 甲基化方向重叠，非 Cox 参数。
S3：三个人脑小脑队列的调整后 delta-age，非血液 Cox 模型。
S4：三分位甲基化组的调整生存曲线，没有逐个人输入、数值切点或可提取的完整基线生存函数。

## 参数列判定

实际计算只用表 3 Coefficient 六项及列名的单位和编码。S23 有单 CpG 更精确系数、标准误、P/FDR 和注释；没有其他临床协变量的更精确系数，不混合精度。
相对危险比无需基线函数。绝对风险、完整模型置信区间、S4 三分位分档所需资料不齐，因此这些功能不实现。
