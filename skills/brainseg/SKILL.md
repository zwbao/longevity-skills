---
name: brainseg
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Runs the published BrainSeg tissue model on an individual's skull-stripped T1-weighted
  brain MRI, or reads an existing BrainSeg tissue label map, and reports cerebrospinal fluid, gray
  matter and white matter volumes in Chinese. Use for BrainSeg brain tissue segmentation or MRI tissue
  volumetry requests. Does not estimate brain age, normative centiles or disease risk.
---

# BrainSeg 脑组织体积

用户命令：

> 用 BrainSeg 处理我已去颅骨的 T1 脑磁共振，给我脑脊液、灰质和白质体积报告。

## 需要的数据与范围

接收出生后的人体三维 T1w NIfTI（`.nii` 或 `.nii.gz`）。必须已去颅骨；不要把普通 DICOM、截图、PDF 或带颅骨的扫描直接送入模型。读取缺失或不正确的数据时，退出码为 3，查看 `out/problems.json`，告诉用户缺什么、需要核对什么。

已有 `BrainSeg` 的 `pred_tissue.nii.gz` 时，可以直接统计。必须确认来源：其他分割软件即使使用 0–3 也不一定有相同含义。脑区图、概率图和病灶图不是本入口的输入。

脚本从 NIfTI 头读取空间矩阵与单位。单位缺失时，核对原始元数据后用 `--spatial-unit mm` 或 `m`；不要猜测。按 SI 精确换算：1 m = 1000 mm，1000 mm³ = 1 mL。

## 执行

先在独立 Python 环境安装 `scripts/requirements.txt`。影像推理另需 Docker；首次运行由脚本取得作者镜像，下载约 17 GB，解包需更多空间。权重、模板、代码和公开参考材料由技能取得，不向用户索要。已有组织标签图的体积统计不需要 Docker。

```bash
python3 scripts/personal_report.py --image /absolute/path/brain.nii.gz --skull-stripped --device cpu --out out
```

有兼容 NVIDIA 环境时可设 `--device cuda`。脚本先在独立工作目录执行作者的预处理，再执行组织分割；原始影像不变。推理容器禁用网络，只在下载镜像时联网。完整模型推理尚未在本技能开发环境运行，失败看 `out/inference.log`，不能用空图或其他模型顶替成功结果。

已有分割图：

```bash
python3 scripts/personal_report.py --tissue-map /absolute/path/pred_tissue.nii.gz --out out
```

`--age`（岁）与 `--sex` 可选，只记录报告背景，不传入模型。模型使用作者镜像的自动元数据流程。胎儿、非人灵长类、多模态融合、脑区和病灶任务不在本入口的产品范围。

输出：`report.md`、`result.json`、`provenance.json`；推理时还保留分割图及 `inference.log`。报告开头保留论文卡片。无效输入退出 3；模型环境故障退出 1，不写出数值结果。不要把后者解释成用户需要重新做检查。

## 解释边界

体积为标签体素数乘以空间矩阵确定的体素体积。全图灰质/白质包括小脑等结构，不等于正文图 7 的大脑区域体积。三类之和含脑脊液，不是经过验证的颅内容积指标。没有论文拟合参数就不计算脑龄、同龄百分位或异常切点；不提供 `--targets`，也不把体积变化作为干预目标。

每份报告原样保留：

> 边界：这是脑影像分割得到的组织体积，不是脑龄、正常百分位或疾病诊断；分割结果需要影像专业人员核对，不能据此开始或停止用药。

方法与材料：[contract.md](references/contract.md)；论文和实现差异：[claims.md](references/claims.md)。

