# 来源与可行性记录

核对日期：2026-11-30（流水线本地时区）。未提供图书馆缓存目录，未复制任何缓存原文进仓库。研究为同行评审期刊文章，JAMA 2011;305(1):50–58，DOI 10.1001/jama.2010.1923。

## 已读取

- [期刊文章页及全文](https://jamanetwork.com/journals/jama/fullarticle/644554)：通过网页读取服务取得全文、Methods、Results、Comment、Article Information、正文表1–3及图说明；普通curl和Jina访问JAMA遇到验证页。
- [PubMed记录](https://pubmed.ncbi.nlm.nih.gov/21205966/)：核对题名、作者、2011卷期年、PMCID PMC3080184及人类队列研究。
- [PMC作者接收稿](https://pmc.ncbi.nlm.nih.gov/articles/PMC3080184/)：直接请求遇到reCAPTCHA；通过Jina公开文本中转读到全文和完整表2，用于逐格二次核对。Europe PMC网页403，fullTextXML接口500。
- [期刊补充PDF规范地址](https://cdn.jamanetwork.com/ama/content_public/journal/jama/8042/jwe05155_01_05_2011.pdf)：普通请求返回MissingKey（需要签名）。通过网页搜索服务打开下列该期刊文件的图书馆代理URL索引文本，读取eTables 1–3和eFigures 1A–M、2、3、4的文字/图说明。原PDF为AMA Supplementary Online Content，封面题名、作者、卷期与目标论文一致。直接PDF下载和截图失败，不声称本地核对过所有图像。

读取到的补充文件链接：

<https://cdn-jamanetwork-com.libproxy.catholic.ac.kr/ama/content_public/journal/jama/8042/jwe05155_01_05_2011.pdf?Expires=1764004328&Key-Pair-Id=APKAIE5G5CRDK6RD3PGA&Signature=XnKKxHi-cLPsVRkepT9rkkDUptfBkpFzKsJzJ~sxW8z6O6-gnLZOH3dDzcj05ah0Etrxpb5SepCWwVToxuXllbAer68h0KiFJl~~ItG~zcIkeuXFp29kzcMxpXXLYqY2VEDrP5T6t3mS1tpO-6X2FPdHLBsb4jVFki90E6ecOh2C0~UunBpcBEfxcMiHEy7aq1Ecd3alFBqQPMYSIwNRuVWxBUFilasTXvc4uCRS5CnEvMo1N16UUXnmDEnDpLQS13Hkv4ni0Nb7XBjoECFFIkZZyUexmqp08uRRuy~lia5V0L8dksGL4CiT7rxP0lIO9MVlFUpmNOD6BvrPT9PEhg__>

该链接带过期时间，运行技能不依赖它。冻结的是计算所需数值事实，不再分发出版社PDF、全文或图像。

## 材料目录及列定义

| 材料 | 内容和列 | 本技能用途 |
|---|---|---|
| 正文表1 | 九队列样本量、人口学、测量距离、随访与死亡 | 证据范围 |
| 正文表2 | Gait Speed m/s；5-Year Survival (95% CI), %；10-Year Survival (95% CI), %；各含Men/Women及Age 65–74/75–84/≥85 | 冻结7×12个生存率格及CI/NE |
| 正文表3 | 不同预测因子组合的C statistic (95% CI)，队列及合并结果 | 不是个人输出 |
| eTable 1 | Study；Hazard Ratio；95% Confidence Interval；p-Value；排除首年死亡 | 不计算个人HR |
| eTable 2 A–C | Caucasian/Black/Hispanic；Gait Speed；5-/10-Year Survival；Males/Females；三年龄组；CI/NE | 已读，不做种族映射；部分文本被水印打断，不转录这些分层值 |
| eTable 3（印刷页11） | Male/Female；Age category (years) 65–74、75–84、85+；Gait speed (meters per second)；中位生存年及CI；NE | 冻结7×6个中位数格及CI/NE；用到的各格文本完整可读 |
| eFigure 1A–M | 按年龄、性别、种族、BMI、健康、住院、慢病、吸烟、功能、辅助器具分层的HR | 不数字化图形 |
| eFigure 2 | 合并生存曲线及number at risk | 背景核对 |
| eFigures 3–4 | 连续年龄与步速的5-/10-year survival probability | 不拟合或重建 |

## 未取得的材料与实现范围

正文Online-Only Material另提“PDF of enlarged Figure 2 graphs”。期刊页只有文字提示及View Large图像链接，未取得该独立PDF；检索论文题名、644554、jwe05155、enlarged等仍未定位可下载PDF。已打开期刊Figure 2的View Large链接，PMC对应图像资源的S3路径返回NoSuchKey。这不是“附件未公布”或“附件没有系数”的证据。

正文和补充目录没有列出单独eMethods、可下载系数表、GitHub/Zenodo/OSF代码或数据仓库。本实现所需全部分类边界和表值，已在正文表2与eTable 3中读到，无需拟合参数或依赖放大图。连续模型的数值参数未在已读材料中取得，因此该连续模型不属于本技能的实现或验证范围。
