# 来源与证据核对

论文：Callow 等，The Journals of Gerontology, Series A: Biological Sciences and Medical Sciences，2026，81(7)，glag143。DOI: 10.1093/gerona/glag143。期刊论文，非预印本；Europe PMC 出版类型为 research-article / journal article。

研究设计：ARIC 第 9 次访视（2021–2022）的横断面分析，虽来自前瞻性队列，本研究不是随访活动改变后认知变化的研究。927 名无痴呆参与者，年龄 76–95 岁，均值 82.71、SD 3.99；男性 388，白人 713，黑人 214。没有独立验证或病例对照组。表 2 提供缺失计数，包括 BMI 10、教育 1、步速 51；补充模型没有单独印分析样本总数，不能把 927 宣称为模型 2 的完整病例数。

物种：人（human，Homo sapiens）；论文称 older adults，无动物或细胞实验。

利益冲突：A.P. Spira 为期刊副主编，曾任 Sequoia Neurovitality、BellSant, Inc.、Amissa, Inc. 和 Synaptic Health, LLC 顾问；A.A. Wanigatunga 与 J.A. Schrack 为期刊 Medical Sciences 编委；其余作者声明无利益冲突。资助为 R01AG075883、R01NS060910、K01AG080122；L. Etzkorn 另获 T32AG000247。

| 论文声称什么 | 补充表实际有什么 | 代码仓库实际算什么 | 同名的另一个项目是什么 |
| --- | --- | --- | --- |
| 逐日活动时间对数比平均后，与四个认知领域分别回归 | 唯一补充 PDF 仅一页表 S1：13 个对比，每个领域有 coef、CI、p-value，额外调整步速 | 全文与补充文件没有链接公开分析代码；本技能是按印出方法的新实现 | 未使用任何同名项目或第三方计算器 |
| MVPA 相对 low-LIPA 越高，四领域表现越好 | 同一对比在步速调整后仍有正系数 | 仅计算此对比，不拼接独立回归 | 不适用 |
| low-LIPA 的负关联在进一步调整后减弱 | S1 的 low-LIPA/high-LIPA 语言 p=0.0514，并非每个对比每个结局都显著 | 不把叙述性总结推广为统一显著性或运动建议 | 不适用 |

## 已打开的材料

- [出版社文章页](https://academic.oup.com/biomedgerontology/article/81/7/glag143/8705147)，可读完整正文的出版社 CDN 页面为 https://oup.silverchair-cdn.com/article-minimal/8705147。
- [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13316422/)，含表 1、2、3 和数据声明。
- [唯一补充文件](https://pmc.ncbi.nlm.nih.gov/articles/instance/13316422/bin/glag143_supplementary_data.pdf)：PMC 直接下载受阻，实际从出版社完整 HTML 的签名 CDN 链接下载，路径为 `/oup/backfile/Content_public/Journal/biomedgerontology/81/7/10.1093_gerona_glag143/3/glag143_supplementary_data.pdf`。文件一页，文字提取及图片核对均完成。无未下载的列出补充文件。
- Europe PMC DOI 检索确认书目信息；其 fullTextXML 接口当时返回 500，已使用上述完整 HTML 和补充 PDF。
- Data availability 指出需经 ARIC DMDA/Central Data Use Agreement 及审批，也可通过 BioLINCC；未列公开下载数据链接、GitHub、Zenodo 或 OSF 仓库。没有为获得受控数据提交申请。

## 选用系数（列顺序：Global cognition、Memory、Executive function、Language）

| 来源及原表行名 | 总体 | 记忆 | 执行 | 语言 |
| --- | ---: | ---: | ---: | ---: |
| Table 3, MVPA to low-lipa | 0.137 | 0.113 | 0.150 | 0.088 |
| Supplementary Table 1, MVPA to Low-LIPA | 0.1118 | 0.0939 | 0.1229 | 0.0626 |

表 3 每领域列名 Coef、CI、p-value；S1 为 coef、CI、p-value。只冻结选用 coef，不以 CI 构造个人预测区间。标准化认知因子分数的生成见 Cognitive assessment；本技能不计算原始测验分数或其标准化。

## 协议与不一致处

非优势腕 ActiGraph Link GT9x，80 Hz 采样，ActiLife 转为 1 分钟向量幅度活动计数；要求佩戴 7 天。分析日中午至次日中午，排除不满 24 小时记录、缺失超过 10% 的日，至少一个有效日；实际有效日表 2 均值 4.77、范围 1–6。入床时段由日记和活动图共同判定，双人核对。床外分类为 SB [0,1853)、low-LIPA [1853,2860)、high-LIPA [2860,5290)、MVPA ≥5290；MVPA 阈值为本样本计数的第 95 百分位，不是可跨设备套用的生理强度标准。

Results 第一段把 β=0.146 和 0.185 称为 active time/out-of-bed，而表 3 对应行写 Time-in-bed to out-of-bed；本技能不实现这条有命名冲突的对比。表 3 low-LIPA/high-LIPA 的 memory CI 上限印为正 0.063，与该行 p 值的解释可能不一致；不使用、不擅改。选用的 MVPA/low-LIPA 行在正文叙述、表 3、S1 内无此歧义。
