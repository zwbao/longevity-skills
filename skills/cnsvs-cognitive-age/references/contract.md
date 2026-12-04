# 产品合同与复现记录

1. 用户提供自己的 CNS Vital Signs 年龄校正标准分、各已提供领域的有效性标记、实足年龄和性别；可选同领域假设标准分，不收集暴力经历或受伤次数。
2. 技能自带从补表 S12 抄录的十五个每分年数及方法段规定的常模均分、年龄限幅，不向用户索取公开材料，执行时不联网。
3. 报告只算各领域认知等效年龄、与实足年龄之差、限幅状态和可选分数情景；不算全局认知年龄、损伤导致的个人损失、实际脑龄、寿命、诊断或法律能力。

流水线任务已授权实现上述个人读出，不另设产品审批。研究为 McFarland 与 Valera，2026，medRxiv，doi:10.64898/2026.09.24.26363984，v1 于 2026-09-27 发布。预印本，未经同行评审。

## 可行性与材料

已读取 medRxiv 全文（包括内嵌 Supplementary Materials）、PMC13622419 全文及 Europe PMC fullTextXML；已下载并打开唯一补充 PDF，印刷页 31–48（PDF 18 页），含方法、补充文字、图 S1/S2、表 S1–S12。逐张表的列名见 claims.md。S12 所需十五个系数齐全；不需个体数据重估回归，也不需另找截距。

- [medRxiv 全文](https://www.medrxiv.org/content/10.64898/2026.09.24.26363984v1.full)
- [medRxiv 附件页](https://www.medrxiv.org/content/10.64898/2026.09.24.26363984v1.supplementary-material)
- [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13622419/)
- [PMC 补充 PDF](https://pmc.ncbi.nlm.nih.gov/articles/instance/13622419/bin/NIHPP2026.09.24.26363984v1-supplement-1.pdf)
- [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622419/fullTextXML)
- [Europe PMC 全部附件](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13622419/supplementaryFiles)：清单为正文插图和一份补充 PDF；`?includeInlineImage=false` 返回仅该 PDF 的 ZIP。
- [FITBIR](https://fitbir.nih.gov/)：已打开论文指定的数据平台首页，论文未给研究数据标识或可下载的个体数据链接，未访问受控账户数据。

本次普通 DOI/medRxiv 请求触发验证页，CDP 代理不可用；通过 Jina 读取 medRxiv 全文和附件页，通过 Europe PMC 官方接口取得附件。PDF 名为 `NIHPP2026.09.24.26363984v1-supplement-1.pdf`，SHA-256 为 `71e8b79ae47c2470a514dfeb41c165e03b9df1c4bbaa9da66450dcfc638f4acc`。未将全文、缓存或 PDF 复制进仓库，只抄录必要常数、少量原文及来源。

补充封面及方法第 37 页提到 Data S1，但该 PDF 到表 S12 即结束；已查 medRxiv 附件页、PMC 附件清单、Europe PMC 全部附件，未找到单独 Data S1，不能称其不存在或内容为空。主文数据声明是向通讯作者合理申请，待研究完成上传 FITBIR。未列 GitHub、Zenodo、OSF 或公开代码仓库；`code_url` 不填，不能用 FITBIR 首页冒充代码地址。STROBE 清单仅称随投稿提交，没有公开下载链接。这些缺口不妨碍按已印出的 S12 常数执行换算，但阻止逐人重算研究人群结果。

## 数学合同

对领域 d，令 s 为 CNS Vital Signs 年龄校正标准分、a 为实足年龄、k 为 S12 的正数 Years per point：

```
gap_unbounded = k * (100 - s)
age_equivalent = min(90, max(18, a + gap_unbounded))
gap = age_equivalent - a
```

100、18 和 90 来自方法第 33–34 页。k 已抄入 presets.py，不重新拟合。方法以原始分对年龄和标准分的系数比说明换算，但直接公布的每分年数已足够，不需要未公布的各回归截距。方向遵照正文“较低分→较年长”及限幅前组均值示例。方法第 34 页第 889–890 行把极低分/极高分外推年龄的方向写反，与前段方向、结果及限幅示例不一致；此处不照抄该反向句。反应时间也输入标准分（高分较好），不输入毫秒，故不额外翻转方向。

年龄输入限于 18–90 岁以避免超出论文常模范围。原研究年龄纳入为 ≥18，未给完整样本年龄上下界，故不伪造 `population.age_years`。性别限制是实现的保守适用范围，不是公式项。标准分 -100 至 200 为明确声明的录入保护而非论文切点。有效性取自报告，不能按标准分高低推断。每个交来的领域须有 score 与 valid=1；未知和无效均停止；其他领域可缺，不补值。

支持 `--targets` 是测验分数的数学情景分析。敏感度为未限幅差值的斜率 -k；在年龄限幅区内相同，限幅之外为零，拐点处不唯一并返回 null。每个目标单独变化及共同变化均按同一公式计算，各域独立，不形成总脑龄，不承诺干预或练习可产生这些变化。

## 先写的复现测试

`tests/test_manifest.py::test_printed_unbounded_psychomotor_gaps` 先于计算脚本编写。

- 表 S3（印刷页 43）精神运动速度：No injury=95.8，Ten or more=86.2；对应有效样本 63/32。
- 表 S12（印刷页 48）精神运动速度 Years per point=1.77。
- 方法第 34 页 895–897 行："Before bounding, mean gaps across the four bands were 7.4, 7.8, 18.7 and 24.4 years, and after bounding they are 9.5, 8.7, 17.3 and 20.8 years."

线性变换在限幅前与求均值可交换，因此由 95.8 和 86.2 得到 7.434 和 24.426，对应印出的 7.4 和 24.4。前两数是计算结果，不作为测试的期望值。期望值固定为原文 7.4 和 24.4；绝对容差 0.21 年覆盖均分 ±0.05 分、系数 ±0.005 年/分、输出 ±0.05 年的组合舍入误差（较大差值处最多约 0.208 年）。没有反推常数。

这验证了线性换算阶段，不是逐人限幅后整套结果的复现。把均分代入再限幅无法产生组内先逐人限幅再平均的结果；不能要求均分 86.2 对应 20.8 年，也不能从均分拟合一个新系数。Data S1 未取得，未复现个人年龄/分数组合或限幅后人群均值。validation.status 因预印本保持 draft，保留上述 examples。个人 JSON 测试沿用印出的限幅前输出；40 岁仅为合成的接口测试年龄。其他测试检验原文均分、上下界、输入错误和情景一致性，不冒充论文示例。
