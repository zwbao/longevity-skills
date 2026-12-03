# 产品合同与可行性

1. 用户提供同一人、同次采血已算好的 Tanaka、Lehallier、Sathyan、Oh conventional、Wang midlife 五项 SomaScan 预测年龄；这些输入不是蛋白浓度、年龄差或 z 分数。
2. 技能开发时核查期刊全文、全部 18 个附加文件及作者代码；运行时不下载数据，也不要求用户取得 EPIC 队列、补充表或原始权重。
3. 报告只输出 Global 预测年龄等权均值及用户自行指定的数学情景；不输出校正年龄差、标准化分数、疾病风险、寿命或干预收益。

本次流水线任务已授权该个人既有年龄合成范围，无需另行确认。所有计算所需常数在实现前核对完毕。文献：Robinson 等，Nature Aging 6:1437–1451（2026），DOI 10.1038/s43587-026-01163-6。

## 完整计算定义

Methods / Proteomic age calculation 指定五个 conventional clocks；Wang 使用 midlife 版；Oh 使用 conventional 而非 organismal 或单器官版。

`Global_age = (Tanaka_age + Lehallier_age + Sathyan_age + Oh_conventional_age + Wang_midlife_age) / 5`

每项权重为 1/5，无额外截距、缩放、参考均值、阈值或训练步骤。不能改变分母，不能用零填缺项。

公开代码固定到 commit `26d72f45574d1ab9778669f1b0dba6754a3215a9`：
[4_ConventionalClockGeneration.R L1558–1575](https://github.com/oliverrobinson2025/Global-proteomic-age/blob/26d72f45574d1ab9778669f1b0dba6754a3215a9/4_ConventionalClockGeneration.R#L1558)。
其中 `clock_names` 第 1、14、15、16、17 项依次为 Oh、Lehallier、Tanaka、Wang、Sathyan；Predicted_Age 的五项和除以 5。该代码另用相同方式合成五项 AgeGap，再 `scale(AgeGap)`；两种变量不可混用。

原文的 age gap 是逐时钟预测年龄减去同年龄处的队列 LOWESS 拟合值，之后平均、z 标准化；不是预测年龄直接减实际年龄。原始代码在队列上拟合 LOWESS（f=2/3、iter=30），没有用于独立个人的冻结拟合曲线。EPIC 个人数据需申请访问。本技能合同只计算不依赖该曲线的 Global 预测年龄，缺失曲线不影响此范围的可行性，但不支持扩展为校正年龄差。

## 验证状态：draft

查阅范围详见 materials.md。主文 Fig. 2B 和补充 Fig. S3 给散点图、相关系数和 MAE，没有能确定同一个人的五项输入及 Global 输出的带标签数值；不能从点的位置重建输入。Source Data Fig. 2 / Figure2B 没有单元格形式的个人读数。

Fig. 2A / Figure2A 的 Mean (SD) age gap in EPIC 给出的 0.08、0.22、0.02、0.05、0.09 及 Global 0.09 是队列**年龄差**均值，不是个人预测年龄。即使均值的线性关系可作总体一致性参考，也不能把这些小数塞进本技能的预测年龄输入并宣称个人复现。各病种 HR、C-index 和相关系数同样不能作为 Global 年龄的期望值。

作者仓库（包括 capsule-9351031-code.zip）包含分析脚本，没有提交其写出的 `output/data_clocks_new.csv`。organage 的示例与测试涉及 Oh 模型，不含本论文五种预测年龄与 Global 输出的配对案例。没有用图像估读、第三方拟合或记忆补充常数。

先写 tests/test_manifest.py，再写实现。没有编造一个“论文病例”：测试只检验公开等权定义的代数性质、输入接口、单位、错误清除和情景变化。测试里的合成数据明确标为合成；不构成 reproduced。inputs_status 和 validation 均为 draft，分级句交由 lsk build 生成。

## 输入与报告约定

- `a` 为年，years/岁与其相同；`mo` 精确换算为 1/12 年，遵循 schema/units.json。这是单位约定，不是估计权重。
- 预测年龄接受 -100 至 200 年，是宽松的软件错误筛查范围，非论文观测范围或临床阈值；保留可能的模型负预测，不截断为零。别名输入必须写单位。未声明 LOINC，未把其他方法的年龄指定为 output_of。
- 五项上游预测的蛋白预处理、SomaScan 版本转换、样本与模型身份须由数据来源确认；该均值接口无法独立验证上游质量。Olink ProtAge、Oh organismal、单器官年龄及 Wang 晚年版不能互换。
- 可选实际年龄只用于 EPIC 入选年龄 35–75 岁的外推提示；可选性别只作背景，不改变结果。输入技术范围为实际年龄 0–120 岁，不等于研究支持范围。
- `--targets` 只接受五项时钟中的部分或全部假设年龄；每项敏感度为 1/5。不是可干预性的证明，levers 中标明 modifiable=false，不生成生活方式建议。
- 缺项、未知项目、错单位、非有限数、越界、冲突重复和文件错误退出 3，写 problems.json。错误报告仍以论文卡片开头并保留边界；清除旧 result.json 和 levers.json。
- 五项年龄平均只输出 `global_age_years`，不输出 Global age gap 或“逆龄”标签。报告不把论文队列风险比当作个人风险。

边界：本报告仅合成五项既有蛋白组预测年龄；不计算经队列校正的 Global age gap、年龄差 z 分数、个人疾病风险或寿命，也不能据此开始或停止用药。
