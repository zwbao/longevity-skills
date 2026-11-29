---
name: gait-speed-survival
description: >-
  Tier A personal readout: computes one person's value with the paper's printed method and reproduces
  a printed example.
  按年龄、性别和四米平常步行用时，查询老年人群的五年与十年生存率、中位剩余生存期及原表置信区间。适用于询问步速与老年生存、身体功能及衰弱的人；保留无法估计的单元格，支持指定用时情景的分组比较。
---

# 步速与生存查表

使用 Studenski 等，JAMA 2011，DOI 10.1001/jama.2010.1923 的正文表2和补充表3。只适用于65岁及以上、社区居住、能完成平常步行测量的人。

用户命令：

```bash
python3 scripts/personal_report.py --measurements measurements.csv --age 75 --sex male --out out
```

测量文件为 `item,value,unit` 三列。填写 `four_meter_walk_time_s`（四米步行用时），单位 `s`；也接受 `ms` 和 `min` 并按清单换算。年龄按岁填写，性别按原文分组填 `male` 或 `female`。

测量口径必须为静止起步、按平常走路速度走4米的用时。不是最快步速、跑步、手环全天平均速度、六分钟步行或其他距离的用时。已有 m/s 测量但没有四米测试口径时，不反推用时；先确认测试距离和起步方法。不能完成测试时不填零。输入合理性护栏不等于临床阈值。

由技能提供冻结的原表数据，不向用户索要论文、补充文件、队列数据或代码。必要的个人资料缺失、单位错误、数值异常、未知字段会退出3，写入 `out/problems.json` 和带论文卡片的中文报告，不留下旧结果。

正常输出 `out/report.md`、`out/result.json` 和 `out/levers.json`。结果是年龄和步速分组的查表值，没有连续插值；NE保留为空并说明原因。原表不单调也照录。95%置信区间不是个人寿命区间。

仅当用户自己提供目标用时时增加 `--targets targets.csv`，表头和输入文件相同，仅允许四米步行用时。报告比较同年龄性别人群的表值差，不能写成运动或加速步行的治疗效果。敏感度按七个已印出的步速档比较，代表点不是推荐目标；年龄和性别不作为目标。

不使用补充表2的种族分层给中国人群套类别，不重建正文图2及补充图3–4的连续模型，不计算个人死亡日期、平均寿命或药物选择。

每份报告先显示论文卡片，保留以下原句：

> 边界: 这是社区居住老年人的观察性人群查表，不是个人寿命承诺；加快步速与表值差异不代表延寿效果，不能据此开始、停止或调整药物或治疗。

来源和访问限制见 [references/sources.md](references/sources.md)，计算合同见 [references/contract.md](references/contract.md)，研究证据见 [references/claims.md](references/claims.md)。
