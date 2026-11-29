# 产品合同与可行性

1. 用户提供自己的 ANGPTL8 血液绝对质量浓度及单位，年龄、性别可选，仅作为上下文。
2. 技能预置正文 Results 3.1 已印出的约略参考位置；运行时离线，不需要用户寻找补充表或队列数据。
3. 报告只给出标准化浓度及其相对约略参考位置的数值关系；不能给出生物年龄、死亡概率、衰弱指数、四分位排名、诊断或干预目标。

这与流水线预先指定的“约250 pg/mL、探索性分档、非临床验证阈值”范围一致。
在材料核查完成后才实现比较；没有用缺失模型参数重建完整模型。

## 常数来源与运算

He 等，Aging Cell 25(8):e70671，2026，Results 3.1、图 2D 对应正文：

> with a pronounced increase in its effect at concentrations exceeding approximately 250 pg/mL.

仅比较 `x < 250`、`x == 250`、`x > 250`，输出 below、at_reference、above。
这些是软件对约略位置的命名，并非作者验证过的个人高低危分类。
等于参考位置时只说明重合，不人为指定高低风险；原文未提供精确变点、邻近区间或测量误差宽度。
不反推更精确切点，不从图上拟合曲线，也不把微小越界解读成生物学变化。

单位换算是质量/体积定义：1 ng/mL = 1000 pg/mL；1 ng/L = 1 pg/mL。
软件范围 0–10000 pg/mL 用于录入检查，不来自论文正常值表；超出范围应核对原报告，不能说是病理异常。
年龄 18–120 岁同样是软件防错范围；论文 Results 3.1 所述总体年龄为23–98岁。
人体 ANGPTL8 检测方法、试剂和跨平台校准未充分交代，因此比较不具有已确认的实验室通用性。
本方法不是能据以设目标的预测模型，不提供 `--targets` 或 `levers.json`。

## 完整模型为什么未实现

表 S5 的七个工作表全部打开：

| 工作表 | 实际内容 | 无法据此确定的内容 |
|---|---|---|
| MBA8_MLP_Model_Structure | hidden_layer_sizes、activation、solver、learning_rate_init、n_layers、n_outputs、output_activation | 输入特征与行的对应 |
| MBA8_MLP_Weights_Layer_1 | 22 × 100 数值矩阵，列名0–99，无特征行名 | 输入顺序、每项单位及变换 |
| MBA8_MLP_Weights_Layer_2 | 100 × 1 权重 | 同上 |
| MBA8_MLP_Bias_Layer_1 | 100个偏置 | 预处理常数 |
| MBA8_MLP_Bias_Layer_2 | 1个偏置 | 预处理常数 |
| MBA8_MLP_Final_Hyperparameters | activation、alpha、batch_size、beta_1、beta_2、early_stopping、epsilon、hidden_layer_sizes、learning_rate、learning_rate_init、max_fun、max_iter、momentum、n_iter_no_change、nesterovs_momentum、power_t、random_state、shuffle、solver、tol、validation_fraction、verbose、warm_start | 每个特征的缩放/归一化常数与完整推理流程 |
| AIMR_XGB_Hyperparameters | Parameter / Value：n_estimators、max_depth、learning_rate、subsample、colsample_bytree、objective、eval_metric、random_state | 已训练树、节点切分、叶权重、完整输出参数 |

正文列出的特征集合包含 Smoking，表 S3 无 Smoking 而有 BMI；图 2F/G 展示缩放后的值。
不能据此猜测 S5 的22行顺序、单位或用原始测量直接相乘。
Data Availability Statement 指研究数据因隐私/伦理限制不公开，需向通讯作者申请。
正文与附件未点名本研究公开 GitHub、Zenodo、OSF 模型仓库；未联系作者。
GSE235529、E-MTAB-12579、E-MTAB-12809 是组织转录组资料，不是人体浓度时钟的拟合参数。

## 验证状态：draft

Results 3.1 与表 S3 给出 A：55岁、ANGPTL8 819.12 pg/mL、模型年龄56.75岁；
B：65岁、198 pg/mL、模型年龄68.48岁。图 2F/G SHAP 顶部年龄还显示56.748与68.483。
Results 3.2 / 图3 / 表S4另有死亡模型案例，正文概率为91%与37%。
这些是完整模型的示例，并不是本浓度位置比较的已印出输出。
我们没有所需完整推理参数，未断言能复现这些年龄或概率。

先写 `tests/test_manifest.py`，再写计算程序；测试使用正文印出的250、819.12和198核对
常数/输入输出接口，并检验单位错误、缺项、超范围、精确等号和旧输出清理。
浓度回显、比较标签是接口检查，不能作为论文预测值复现，因此不填写 reproduced 示例。
没有反推、拟合或补造常数；没有把单个浓度解释成一个人的年龄变化。
