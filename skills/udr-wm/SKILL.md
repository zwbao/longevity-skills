---
name: udr-wm
description: >-
  Tier A draft: the paper's printed example is not reproduced yet, so treat the readout as
  provisional. Extracts 128 UDR-WM white-matter imaging phenotypes from a person's affine-registered
  whole-brain fractional anisotropy NIfTI map using the authors' pretrained encoder. Use for requests
  to compute UDIP-FA or white-matter deep imaging features from diffusion MRI. Reports Chinese feature
  values without brain age or disease risk.
---

# UDR-WM 白质影像表型

用户提供自己的全脑 FA NIfTI 图，且处理记录确认已经按论文流程完成 MNI152 **仿射**配准。
接受论文空间网格的 182×218×182 图像、无量纲 FA 体素值 0–1；不接受原始 DICOM、未配准图、
FA 骨架图、非线性配准替代品、标准化后的图、脑区平均 FA 或报告截图。
空间头信息匹配不能证明解剖配准正确，仍需由影像处理人员核对。

```bash
python scripts/personal_report.py --fa-map /path/to/my_FA_MNI152_affine.nii.gz --registered-mni --age 65 --out out
```

先安装 `scripts/requirements.txt`。`--age` 可省略，只影响适用范围提示；`--fa-unit` 默认 `1`。
`--registered-mni` 是根据处理记录作出的确认，不能为绕过检查而填写。

技能自动下载作者的 `AE_FAMAP.ckpt`（约 1.66 GB），核对固定 SHA256，并缓存至
`$XDG_CACHE_HOME/longevity-skills/udr-wm/`（未设置时为 `~/.cache/longevity-skills/udr-wm/`）。
可用 `--cache` 改位置；`--checkpoint` 仅供使用已有、同一 SHA256 的缓存。
CPU 推理需要数 GB 内存，首轮下载较慢。个人影像在本地处理，不上传。
不要向用户要 checkpoint、UKB 队列、补充表、GWAS 数据或作者的本地文件。

输出 `out/report.md`、`out/result.json`（`udip_fa_0` 至 `udip_fa_127`）及 `out/provenance.json`。
缺项、格式、单位、范围或配准确认有问题时退出 3，写 `out/problems.json`；模型获取或运行失败退出 2，
问题报告说明是环境问题，不让用户重新测量。失败时清理旧结果，避免误读上次的成功输出。

这些维度没有统一的“越高越好”方向。本技能不输出脑龄、衰老速度、百分位、疾病概率或正常／异常分档；
不提供目标值模拟，因为潜在坐标不是可直接设定的健康目标。

每份报告必须保留：

> 边界：这是研究用的白质影像表型，不是脑龄、疾病诊断或个人患病概率；不能据此开始、停止或调整药物。

验证限制和上游推理脚本的 BN 差异见 [产品合同](references/contract.md)；
材料核查见 [论文核查](references/claims.md)。
