# 产品合同

1. 用户提供自己的、按论文流程完成 MNI152 仿射配准的全脑 FA NIfTI 文件及配准确认；年龄可选。
2. 技能自行获取作者公开的完整预训练权重，核对 SHA256 并缓存；不要求用户提供研究队列或补充表。
3. 报告只输出该编码器的 128 维无量纲坐标；不输出脑龄、患病概率、正常区间、百分位或干预目标。

这是用户已授权的流水线实现范围。论文是 Zhao 等，Nature Communications 17, 7150 (2026)，
DOI 10.1038/s41467-026-73996-z；在线发表 2026-06-03，期刊网页标示版本日期 2026-07-24。

## 编写前完成的可行性核查

2026-12-04 已获取期刊完整 HTML，下载并打开全部六个 MOESM 附件；检查所有15张补充数据表的列，
读取 Source Data 的全部89个科学文件（包括3个 NIfTI 空间图和 Cytoscape 会话内的目录/CRC），
克隆作者 GitHub 并下载完整 Google Drive checkpoint。Zenodo 19739801 的网页、API 和 JSON 导出均返回
403，无法检查该存档；已经从论文同时指向的 GitHub 获取代码。材料原件均留在临时缓存，不进入技能。

权重地址：<https://drive.google.com/file/d/1wPO-DoaXAD-kil6FZCNOGuWg9cOX9eql/view>

SHA256：`ded01a7c1926741ccbac284578889dad750265f817176e4409b7153addd05f83`。

代码固定至 `c566e2a53e32085c4553c01e8cb32f0273914f04`：
<https://github.com/ZhiGroup/UDIP-FA/tree/c566e2a53e32085c4553c01e8cb32f0273914f04>。

完整 checkpoint 的154个 state_dict 条目与作者 `Model/model.py` **严格匹配**，参数及缓冲量均有限。
完整模型138,124,497个可训练参数，与 Methods 的138.12 million相符；该计数不是个人结果复现。
推理只需编码器，不需解码器、优化器状态或重新训练。模型下载可用；无需推断或拟合任何权重。

## 常数及操作定义

| 项目 | 数值／操作 | 一手出处 |
|---|---|---|
| 输入大小、潜在维度 | 182×218×182；128 | Methods “Unsupervised deep neural network for representing FA maps”；Supplementary Fig.1 |
| 卷积、池化、线性层 | 通道1→16→32→64→128→256；3×3×3卷积；池化核2；padding依次(1,1,1)、(0,1,0)、(1,0,1)、(0,0,0)；线性层256×12×14×12→128 | 固定版本 `Model/model.py` |
| BatchNorm 与 LeakyReLU | PyTorch默认参数；所有已训练的权重、偏置、运行均值及方差 | `Model/model.py`、Supplementary Fig.1图例“Conv3D + BN + LeakyReLU”及 checkpoint |
| 图像网格 | affine=[[-1,0,0,90],[0,1,0,-126],[0,0,1,-72],[0,0,0,1]]，1mm，LAS | Source Data Fig.2e.nii、Fig.2f.nii、Fig.2g.nii三份头信息一致 |
| 强度标准化 | 用非零体素的均值与总体标准差；对**所有**体素做(x−mean)/std，转float32 | `Model/dataset.py` 的 `load_and_normalize_nifti`，不是仅改变非零体素 |
| FA合法输入 | 无量纲0–1；拒绝百分数、负值、NaN、无穷、全零、零方差 | FA量定义及输入质量检查；不是论文的健康界值 |
| 网格比较误差 | 绝对误差1e-4、相对误差0 | 本实现的NIfTI浮点头信息校验容差，不是模型参数 |
| 年龄范围提示 | 40–80岁；年龄不参与编码 | Methods “FA maps acquisition and preprocessing” |

网格检查只核对空间头信息，不自动重排、插值、裁剪或做配准；`--registered-mni` 必须依据处理记录。
Methods 明确写 FSL FLIRT 的仿射部分；Reporting Summary 混写“linear registration using FSL FNIRT”，
此处采用正文及 README 的 affine registered 定义，未擅自执行非线性配准。

### 上游推理差异

`Model/inference.py` 删除 `running_mean`、`running_var`、`num_batches_tracked` 后用 `strict=False` 加载，
但同版本模型仍使用 BatchNorm3d。这样会让运行统计量保留初始化值。该技能保留 checkpoint 中的全部编码器
统计量，以 `strict=True` 加载，任何缺失或形状不匹配都会失败；没有随机初始化权重的回退。
这是依据架构图和完整权重作出的实现选择，**不声称已重现作者发布的表型坐标**。
旧 Lightning checkpoint 中两个回调类只作元数据键，本实现使用无行为本地占位类及 `weights_only=True`
读取；不运行任意 pickle 对象，不需要安装 Lightning。文件下载后先核对 SHA256。

## 为什么 validation 是 draft

全文及 Supplementary Information图1–20没有给出可读取FA输入与128个对应结果的配对例子。
Supplementary Data 1–15是回归解释率、遗传率、SNP、基因、网络和药物关联，不能提供FA编码器权重替代品。
Source Data Fig.2a_1.csv提供QT0–QT127的表型向量，但无对应原始FA影像；Fig.2a_2.csv是脑区平均FA；
Fig.2c.csv提供true_age/pred_age_svr，未提供相应已训练SVR及完整输入，不能据此计算脑龄。
Fig.2e/f/g.nii是区域统计图，**不是个人FA输入**。公开可视化页面 WM_stat/Dim_0.csv 是脑区富集统计，
不是个人向量或健康阈值。没有把群体MAE、AUC、参数数目或输出维数冒充个人预测示例。

`tests/fixtures/published_vector.json` 来自 Source Data Fig.2a_1.csv 首条记录的 QT0–QT127，去掉标识符。
仅用于**模拟推理后的报告序列化测试**，不把合成输入与这个向量配成论文例子，不用它声明复现。
测试先于实现写入；覆盖打印架构尺寸、输入拒绝、标准化与上游定义一致、缺权重拒绝、旧输出清理及报告卡片。
不能利用该向量拟合、校准模型，也没有从脚本输出反造期望数值。

2026-12-04 实测：使用完整作者 checkpoint 在 CPU 上处理一张人工构造、合法网格和取值的合成FA图，
生成128个有限数值、中文报告及溯源文件。没有把这张合成图称为人体数据，也没有冻结其输出作为期望值。
运行环境为Python 3.12、PyTorch 2.15.0+cpu、NumPy 2.5.5、NiBabel 5.5.0。
`lsk check-skill udr-wm`、`lsk check`通过；`lsk test udr-wm`与`lsk test --changed origin/main`
均实际执行并通过12项测试，无技能测试跳过。检查器提示相邻coach/analyst仓库未配置，相关跨仓检查按其规则跳过。

## 公开资源与再分发

正文及其Source Data标示CC BY 4.0，仅冻结一条表型值用于报告接线测试，并在manifest登记来源及SHA256。
GitHub README显示MIT徽章，但该版本没有LICENSE文件；不将1.66GB checkpoint或上游源文件复制到仓库。
技能自行定义同一编码器架构并指明来源，权重按用户运行时从作者公开地址获取。
