# 研究与来源核查

Brendler等，medRxiv，2026；DOI 10.64898/2026.07.15.26358187，v1发布于2026-07-17。
预印本，未经同行评审。

- 研究设计：人体测量方法初步验证，含健康人构念效度、健康人重测与临床横断面病例对照；不是随机试验，也未验证患者纵向进展预测。
- 全部样本：技术验证43名健康人，33名于60–90天复测；临床比较健康对照81名（含原43名，并包括16名至少58岁的健康老年对照），BeCOME 53名、ODI-CC 23名、Memory Clinic 13名，患者共89名。43和81不能相加为独立对照总数。
- 物种：人（human participants）；无动物实验。
- 利益冲突：Victor Spoormaker从Roche、Sony、Boehringer-Ingelheim获得咨询报酬，并为biomentric UG共同创始人。资助：德国GoBio项目03LW0460。

| 论文声称什么 | 补充材料实际有什么 | 代码仓库实际算什么 | 同名或相关项目的区别 |
|---|---|---|---|
| 个人标准化后汇总条件均值，取2-back减0-back | 补充材料入口未列独立附件；Data/Code说明患者数据非公开 | Unity场景、n-back呈现、按键事件及瞳孔直径记录；没有本文统计分析脚本 | 不是一般手机摄像头瞳孔测量或普通眼底照相 |
| 随认知负荷增加的相邻条件差异 | 数值在正文Results和PDF第14页，不在额外系数表 | NBackTask读取实验呈现序列，不输出认知诊断概率 | 引用的实验室眼动研究不替代本VR研究 |
| 健康人反应具有重测稳定性，患者组反应形状有差异 | Table 1是人口学和诊断构成；Figures 1–4是流程、条件反应、重测和临床组比较 | 没有冻结的个人正常范围、预测权重或认知评分模型 | 原始数据需向作者申请及伦理批准，未当成公开下载源 |

## 实际打开的材料

- [文章页](https://www.medrxiv.org/content/10.64898/2026.07.15.26358187v1)、[全文](https://www.medrxiv.org/content/10.64898/2026.07.15.26358187v1.full)与[37页PDF](https://www.medrxiv.org/content/10.64898/2026.07.15.26358187v1.full.pdf)：直连被Cloudflare拦截，已用web-access允许的Jina页面/PDF文本代理取得并核读。没有机器上的图书馆缓存。
- [补充材料入口](https://www.medrxiv.org/content/10.64898/2026.07.15.26358187v1.supplementary-material)：返回文章通用内容，无独立附件条目，页面导航也无补充材料标签。正文/PDF未点名独立Supplementary Tables、Appendix或eMethods；不能据此声称不存在未公开材料。
- [Data/Code](https://www.medrxiv.org/content/early/2026/07/17/2026.07.15.26358187.external-links)：非公开患者数据声明，无Zenodo或OSF数据下载链接。
- Table 1单独展开地址未返回表格；已在PDF第19页读取表格。列为Characteristic、Healthy Controls、BeCOME、ODI-CC、Memory Clinic；行含Age M(SD)、Sex及Clinical Diagnosis。没有个人评分系数或算例。
- [VR-Experimental-Presentation](https://github.molgen.mpg.de/spoormaker/VR-Experimental-Presentation)：成功克隆并检查提交`2ccb89ec785933fcf779f7caa8c7f5ff61eec6e9`。主要检查Assets/MPI/NBack/NBackTask.cs、Assets/MPI/eye/EyesRecorder.cs及EyesDataSource.cs；文件清单无Python/R/Matlab分析脚本。未运行Unity或真实设备采集。

下载文本及代码只保存在临时目录，未将论文全文、患者数据或代码仓库复制进技能。

## 原文内部差异

Methods写区块均值而Figure 2图注写六秒窗，本技能不解决原始信号取窗；
n-back段落写每区块16字母，同时写4 targets与8 non-targets，计数不一致。
Table 1中Memory Clinic女性5、男性7之和少于总数13，原文未解释；不补推缺失性别。
ICC为群体信度，不能变成个人正常值；不同参考指南的标签不用于个人分档。
报告以这些限制为前提，仅作已处理测量值的算术汇总。
