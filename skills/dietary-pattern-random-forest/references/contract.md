# 产品合同与可行性核查

1. 用户提供自己的十二项食物选择二元回答，可提供年龄、性别及部分目标回答。
2. 技能自动下载作者公开的固定版本随机森林，校验哈希并读取树结构；不需要用户找论文、补充材料或训练队列。
3. 报告只给三种饮食模式、森林投票占比及用户目标情景的分类变化；不预测个人 baPWV、心血管事件、寿命或饮食改变的因果效应。

本次为已授权的自动流水线转换，按上述范围直接实现。方法名为 dietary-pattern-random-forest。

## 来源与完整性

Chen 等，npj Aging 12, 182 (2026)，DOI 10.1038/s41514-026-00486-3；已读取出版商完整 HTML、表1–3、图1–3图注和唯一补充文件 `41514_2026_486_MOESM1_ESM.pdf`（13页；图 S1–S6、表 S1–S7）。没有浙江大学本地缓存可用。网页与补充原文件只用于临时审阅，没有复制入仓库。

- 全文：https://www.nature.com/articles/s41514-026-00486-3
- 补充：https://static-content.springer.com/esm/art%3A10.1038%2Fs41514-026-00486-3/MediaObjects/41514_2026_486_MOESM1_ESM.pdf
- 代码：https://github.com/CChen0901/Dietary-Pattern-Classification
- 已克隆并检查 README.md、rscript/Predict_Demo.R、data/mock.csv、model/Prediction_Model；固定提交 `cd93d959bd3be225b612e6bed1bbb02402288934`。
- 模型 SHA-256：`1764f4910e3b6b7508931761a7406baff72d3eb2758d8fefd7da822578c60200`。上游没有 LICENSE，不在本仓库存放或改写模型，由程序获取原文件并缓存。
- 论文 Data availability：原始个体数据因隐私及伦理限制不公开，可向作者申请；没有另一个公开数据下载链接。Code availability 指向上述仓库，其余分析脚本须联系作者。本次未联系任何人。

模型保存完整 500 棵树：`ndbigtree`、`nodestatus`、`bestvar`、`treemap`、`nodepred`、`xbestsplit`，以及 `xlevels`、`ncat`、`classes`、`cutoff`。三个 cutoff 均为模型所存的三分之一，直接读取，不另造权重。模型含 926 个训练结局记录，但不含可用于复算 AUC 的测试集及输入；此数量来自文件检查，不冒充论文印出的训练样本数。

## 输入对应关系

Methods / Dietary assessment 是频次定义来源：四种碳水食物每天至少两次；乳制品、海鲜、豆制品每周至少四天；口味类“frequently consumed”没有量化次数。未规定统一回顾期、克重、能量或份量。个人表以单位1的0/1表示否/是；不接受其他单位换算，不标 LOINC。

模型的十二项顺序为 SaltyFoods、WholeGrains、SmokedFoods、Tubers、OilyFoods、ProcessedCarbs、SpicyFoods、RefinedGrains、Soy、Dairy、Seafood、BitterFoods。每项 `xlevels` 均为 `[y,n]`，因此是为R因子水平1、否为水平2。公开脚本注释确认 y=yes、n=no；实现依据保存的水平逐项取索引，不按字母排序。类别 DP1、DP2、DP3 的名称映射来自作者脚本。

作者 mock.csv 的 RootVegetables、DairyProtein、SeafoodProtein、SoyProtein 与模型的 Tubers、Dairy、Seafood、Soy 不同；正文同义食物类别与代码注释支持对应，本技能收作别名。README 的 Spicy-Food、脚本注释 SpicyFood、表S7的 ProcessesCarbs 也为拼写变体。示例还包含不参与分类的四项食物；个人接口只收十二项，额外项目明确报错。上游 README 的仓库路径下划线、模型文件空格与实际路径也不一致，采用实际文件路径。

## 算法与验证边界

模型通过 `rdata==1.1.0` 解析 RDS。树遍历依据 randomForest 4.7-1.2 的 `src/classTree.c::predictClassTree`：类别位掩码为1走左子树，否则右子树，叶节点为终止状态−1；按500棵树归一投票，用模型 cutoff 比较。源码：https://github.com/cran/randomForest/blob/4.7-1.2/src/classTree.c 。没有重新训练、拟合、推导或舍入参数。

R 默认在最高票并列时随机选择；本技能保留全部并列类别，输出 `tie:DP1|DP2` 等，明示无法唯一归类。此处是报告政策，不是新增医学阈值。敏感度为把一个回答0/1翻转后的离散差，不计算二元变量的连续导数；类别没有高低顺序。

未找到刊载个人输入—输出算例：全文与表1–3仅有群体描述和回归结果，补充表S1–S7为MCA、群体特征、回归、特征筛选及重要性；图均为群体可视化；mock.csv没有输出列，README和脚本没有打印预期分类。不能以自己运行模型所得结果充作论文答案，也不能以表2群体baPWV均值为个人预测。因此 validation 和 inputs_status 均为 draft。

测试先写 Table S7 的已印出特征重要性对照，作为文件身份及解析核对，不作为个人预测复现。MDA按 randomForest 定义由存储的置换均值除以其标准误计算；MDG直接读取。SaltyFoods对DP1的存储值计算约6.97而表印6.96，Seafood对DP1约11.17而表印11.16，差异约0.01，未修改模型以迎合表格。其余重点核对数字在表格末位精度内。CLI测试将机器结果与直接读取同一已校验模型的运行值核对，只验证接口；不升级论文验证状态。

另于2026-12-04完成全部4096种二元回答的工程核对：将randomForest 4.7-1.2原始`predictClassTree`函数编译为临时共享库，仅用标准内存分配替代R内存宏，与Python实现逐例比较，500棵树的三类投票无差异。5种回答出现最高票并列，均按本技能规则保留并列类别。可用 `python scripts/verify_upstream.py` 重做（另需gcc、联网取得哈希固定的源码；不打包上游C代码）。这是同一模型的两种执行路径核对，不是独立外部验证，也不是刊载个人算例，故不升级 validation。

边界：本报告只描述问卷回答对应的饮食模式，不预测个人动脉硬度、心血管风险或寿命；横断面关联不能证明改变饮食的因果获益，不能据此开始或停止药物。
