# 材料与可行性审计

核查对象：DOI 10.64898/2026.11.10.26367467，medRxiv v1。
本机无用户所述图书馆缓存；全文原件与下载中间文件仅留在临时目录，没有复制入仓库。

- [文章全文](https://www.medrxiv.org/content/10.64898/2026.11.10.26367467v1.full)：完整读取Results、Discussion、Methods、声明与图注；直接访问遇到403，通过web-access允许的Jina转换读取。
- [PDF](https://www.medrxiv.org/content/10.64898/2026.11.10.26367467v1.full.pdf)：转换服务报告39页；读取正文及Table 1、Supplementary Tables 1–2的文本。末尾Supplementary Table 3未被PDF文本提取，另读展开图像，未把空文本当作无内容。
- [源XML](https://www.medrxiv.org/content/early/2026/11/23/2026.11.10.26367467.source.xml)：读取方法与材料清单，证实表格是graphic，内嵌补充材料为Figures 1–3和Tables 1–3，未列独立xlsx、Appendix、eMethods或研究分析仓库。
- [补充材料入口](https://www.medrxiv.org/content/10.64898/2026.11.10.26367467v1.supplementary-material)：只呈现摘要与声明，实际材料内嵌全文，不据此判定材料不存在。
- Supplementary Figure 1（全文F7）：已读队列纳排与质量控制图注；Supplementary Figure 2（F8）：已读移位WMH尺度上NHA/NHW比的定义；Supplementary Figure 3（F9）：已读NACC扫描/中心规格及逐中心排除分析。大图直接下载403，全文截图中的懒加载图像为空；未将这些图的不可读坐标或数字用作常数或复现值。
- Table 1：EHBS特征；Supplementary Tables 1–2：NACC/HABS-HD特征。列名Characteristic、NHA、NHW、P value；单元格从PDF读取。
- [Supplementary Table 3展开图](https://www.medrxiv.org/highwire/markup/1353789/expansion?width=1000&height=500&iframe=true&postprocessors=highwire_tables%2Chighwire_reclass%2Chighwire_figures%2Chighwire_math%2Chighwire_inline_linked_media%2Chighwire_embed)：通过浏览器截图转换读取图像。列名Model、n (NHA)、Primary model β (95% CI)、Adjusted model β (95% CI)、Change in β (%)、P value。EHBS primary beta为−0.189，NACC为−0.123，均与正文两位小数相符。本技能采用正文值，不混用不同complete-case样本的行。
- [ANTsX/ANTs](https://github.com/ANTsX/ANTs)：Methods 4.3明确链接；已浅克隆到临时目录并检查README及源文件，这是N4校正/配准工具，不是本文拟合回归模型。未运行影像处理，也不声称克隆到了研究模型。nnU-Net、FreeSurfer及bullseye是引用的处理方法，本文未链接自己的完整执行流水线。
- [NACC](https://www.naccdata.org)及[HABS-HD数据申请页](https://apps.unthsc.edu/itr/data)：均打开；数据需要研究申请。EHBS按Data availability须向作者合理请求并签署数据使用协议；未申请、未下载个体数据，也未发信。没有发现本文链接的Zenodo或OSF数据包。
- 元数据回退还检查了Crossref、medRxiv API、OpenAlex和Europe PMC（PPR1376960；无PMCID）；其开放链接仍指向medRxiv。全文取得后未用摘要代替方法。

## 可行性结论

拟实现的是两个体积之间的交互项差分，所需全部数值均在Results 2.2与Methods 4.3–4.4直接印出；不依赖未读出的图像数字、个体队列、截距或训练权重。没有完整公开参数的绝对记忆预测不在实现范围。
正文与补充表提供系数，不提供可直接逐例复现的完整个人输入—输出表；故保持draft，不伪造示例，也不把合成测试填入validation.examples。
