# 产品合同与可行性核查

论文：Huang 等，npj Digital Medicine 9:835（2026），DOI 10.1038/s41746-026-02894-x。核查日期：2026-12-03。

1. 用户提供自己已去颅骨的单次 T1w 三维 NIfTI，或已由 BrainSeg 产生的组织标签图；空间单位须在头信息中或经原始元数据核实后提供，年龄、性别可选。
2. 技能自行取得作者固定摘要的 Docker 镜像（包括模型权重、文本编码依赖与模板），在本地运行作者的预处理及组织分割；不向用户索要公开权重、训练队列、补充表或真实标签。已有分割图时不运行模型。
3. 报告只给出脑脊液、灰质、白质及其总和的体积。没有 GAMLSS 的完整拟合对象或参数，不计算图 7 百分位、脑龄、年龄差、异常分级或病灶判断；本入口也不实现脑区分割、病灶、多模态融合或胎儿/动物报告。

该合同按流水线任务授权执行，不需要额外互动批准。公开模型使组织分割可行；图 7 拟合对象缺失只限制其规范化解释，不以统计曲线替代分割模型。

## 已打开的材料与所需常数

| 材料 | 定位与核查结果 |
|---|---|
| [期刊全文](https://www.nature.com/articles/s41746-026-02894-x) | 读 Introduction、Results、Methods、Data/Code availability、利益冲突及图注；方法为组织分割、106 区划分和病灶标注，图 7 是队列 GAMLSS 拟合。 |
| [正文表 1](https://www.nature.com/articles/s41746-026-02894-x/tables/1) | 打开单独表页，核对各队列训练/验证/测试人数；其数值与正文汇总有不一致，见 claims.md。 |
| [唯一补充 PDF](https://static-content.springer.com/esm/art%3A10.1038%2Fs41746-026-02894-x/MediaObjects/41746_2026_2894_MOESM1_ESM.pdf) | 完整下载并打开，包含合成方法、补充图和表 1–16。表 6 为标签索引对应；表 10 为性别及年龄组体积均值、标准差、置信区间、效应量和 P 值；表 13 为合成配置，不是已训练的神经网络权重。页面未列出额外 xlsx/Appendix/eMethods 文件。 |
| [作者仓库](https://github.com/IDEALab-Brain/BrainSeg/tree/9e875f8ef79ed55dba097cb6fc8578185dd3d374) | 完整克隆到仓库外。读取 README、Inference.py、dataloader.py、BrainSeg/BCLIP 代码、preprocessing.py、环境配置、Docker 文档及 Sample/Vis_Sample 目录。代码和预处理样本存在；根目录脚本有本地路径占位，不能原样当作完整安装流程。 |
| [Docker v1 文档](https://github.com/IDEALab-Brain/BrainSeg/blob/9e875f8ef79ed55dba097cb6fc8578185dd3d374/Dockers/README_v1.md) | 提供 preprocess、tissue 等任务、输入/输出路径、CPU 选项与已打包依赖。用户负责先去颅骨。固定镜像摘要；不重写网络，也不使用随机初始化权重代替成品。 |
| [Docker 标签元数据](https://hub.docker.com/v2/repositories/brainseg/brainseg/tags/v1) | 摘要为 sha256:9e8ea623fcbd819fca4a05a438b5a751fa68559ce06e32f1e67a8c0eeb7316ca；压缩大小 17,146,643,699 字节。此运行环境未下载/执行完整镜像，故未验证其中权重与独立下载文件相同，也未验证端到端模型输出。 |
| [BrainSeg_tissue.pt](https://drive.google.com/file/d/1oHgnOyCLNxjO3tn2iKG54-cyIEsKkVNS/view) | 完整下载 837,755,746 字节；ZIP CRC 检查通过，包含 PyTorch tensor storage。SHA256：5e79d523824b8e5b0872c460994ad5ba617dd3ac89f5cc1450a80077517a3aa8。只检查归档，不执行 pickle。 |
| [BCLIP.pt](https://drive.google.com/file/d/1yXsnsFRHFc_uZ84JoWh8wF63WGZjDdNh/view) | 完整下载 569,677,845 字节；ZIP CRC 检查通过。SHA256：327523a99537145bbadc10923e9f9552a2497c26de265c2af09ed6c032bfbb7f。 |
| [脑区权重](https://drive.google.com/file/d/13Vl_3yaOgaWhUhdkS2IekR-sQnV4oCrA/view)、[病灶权重](https://drive.google.com/file/d/1qnw8pV1c6n0_kwUJx9iQXCJvDboFmxce/view) | 两个文件页面均可打开，分别显示 BrainSeg_parc.pt、BrainSeg_lesion.pt；本入口不用，未下载其大文件。 |
| [BiomedCLIP](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224)、[BiomedBERT](https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract) | 打开官方模型元数据；作者 Docker 文档声明已打包离线依赖。源代码部署还涉及 open_clip 配置修改，故本技能不声称能直接执行未修改的根目录 Inference.py。 |

作者样本和上述下载全部留在仓库外；不随技能复制原文、扫描、神经网络权重或整份代码。作者 README 的许可文字与链接不一致；此技能不再分发这些资产，不重新解释其许可。

## 计算定义和范围

- `Inference.py::eval_tissue_seg` 按输出通道 1、2、3 分别打印 CSF、GM、WM，通道 0 为背景。这是本技能的唯一组织编码；补充表 6 的 1–106 是另一套脑区编码，不能混用。
- 每类体积：该标签体素数 × `abs(det(affine[:3,:3]))` × 空间单位到 mm 的换算因子的三次方 ÷ 1000，输出 mL。计数与 SI 单位换算是工程上的体积计算，不是论文的回归方程、阈值或临床风险公式。
- `1 m = 1000 mm`、`1000 mm³ = 1 mL` 为精确定义，不拟合系数。只接受 NIfTI 已声明的 mm/meter，或经核对后为未知单位提供 mm/m；拒绝冲突单位。原始影像进 Docker 前统一到 mm，平移项一起转换，不改图像强度。
- 作者推理保存 NIfTI 时可能丢失空间单位。仅对本脚本刚生成的 Docker 输出，依据 v1 文档固定 MNI152 1 mm 模板使用 mm；对用户自带标签图不套此默认值。
- `age` 0–100 岁是本入口出生后人群范围，不是异常切点；可选年龄/性别只记录，不进入推理提示。没有目标变量或可调风险系数，因此没有 `--targets` 或 levers。
- 总体积为三类之和，含 CSF。全图 GM/WM 包含小脑等，不能称作图 7 的 cortical/subcortical GM，也不能称作颅内容积。

## 复现边界与测试

在写实现前查找了正文图 2–7 的图注、补充图和表 1–16、代码 Sample/Vis_Sample 与 test.xlsx；随后另下载并目视核对了正文图 3、5、6、7 原图。图 3、5、6 是定性结果，没有个体体积或 Dice 注数。图注的队列准确率、表 10 分组体积和图 7 峰值年龄没有与一个公开预测标签图配对，不能拿它们给本技能的个人体积统计做预设期望值。图示样本可以作为后续完整模型复现的起点，但本轮未跑模型重算其 Dice。没有反推或拟合 GAMLSS 参数，没有用第三方输出造常数。

先写 `tests/test_manifest.py` 再写实现。测试内的微型数组明确为工程夹具，只验证标签约定、三维物理体积守恒、米/毫米等价、坏标签、单位冲突、缺失输入、年龄范围与旧结果清理。独立的体素计数/头信息乘积核查 JSON 的单位和数据流，不是论文印出的个人例子。测试不把工程性质标成 `validation.reproduced`。`inputs_status` 与 `validation.status` 均保持 `draft`。

另对作者 `Sample/sub001/tissue.nii.gz` 实际执行了标签图读取、体积统计和中文报告生成，成功完成；该文件是作者样本的参考标签，不能称作本技能跑出的预测。本轮不把这次程序输出倒填为测试期望值。Docker 编排测试使用明确标注的模拟进程，只检查输入暂存、米到毫米的几何转换、命令次序、固定镜像与断网推理参数，不替代真实推理验证。

报告固定边界：这是脑影像分割得到的组织体积，不是脑龄、正常百分位或疾病诊断；分割结果需要影像专业人员核对，不能据此开始或停止用药。
