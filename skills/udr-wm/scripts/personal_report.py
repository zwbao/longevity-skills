"""A local FA image to 128 UDR-WM features; no brain-age or disease head."""
import argparse
import json
import os
from pathlib import Path

import nibabel as nib
import numpy as np
import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, CHECKPOINT_SHA256, CODE_COMMIT, IMAGE_AFFINE, IMAGE_SHAPE, LATENT_DIM

MANIFEST = skillkit.load_manifest(__file__)
TITLE = "白质影像表型报告"


def problem(kind, text, key="fa_map_fraction"):
    return skillkit.Problem(key, "FA 影像", kind, text)


def normalize(data):
    # Exact operation in upstream Model/dataset.py: mean/std use nonzero voxels;
    # the resulting affine intensity transform also applies to the background.
    nonzero = data[data != 0]
    return ((data - nonzero.mean()) / nonzero.std()).astype(np.float32)


def read_image(args):
    problems = skillkit.check_scalar(MANIFEST, "age", args.age)
    if not args.fa_map or not Path(args.fa_map).is_file():
        return None, problems + [problem("missing", "缺少可读取的个人全脑 FA NIfTI 文件；需要扩散 MRI 生成的 FA 图，不能用影像报告文字或脑区平均值代替。")]
    if not args.registered_mni:
        problems.append(problem("registration", "需要确认影像已经按论文流程做 MNI152 仿射配准（--registered-mni）；本技能不执行或猜测配准。"))
    try:
        image = nib.load(args.fa_map)
        if image.shape != IMAGE_SHAPE:
            return None, problems + [problem("shape", "FA 图必须为 182×218×182 的三维全脑图；不自动缩放、裁剪或使用骨架图。")]
        if not np.allclose(image.affine, IMAGE_AFFINE, rtol=0, atol=1e-4):
            problems.append(problem("orientation", "影像网格或方向不匹配论文公开空间图的 MNI152 网格；请由影像处理人员核对配准与方向。"))
        qform, qcode = image.get_qform(coded=True)
        sform, scode = image.get_sform(coded=True)
        if qcode and scode and not np.allclose(qform, sform, rtol=0, atol=1e-4):
            problems.append(problem("orientation", "NIfTI 的 qform 与 sform 不一致，需要先核对空间信息。"))
        data = image.get_fdata()
    except Exception as e:
        return None, problems + [problem("format", f"FA 文件无法按 NIfTI 影像读取：{e}")]
    if not np.isfinite(data).all():
        return None, problems + [problem("nonfinite", "FA 图含 NaN 或无穷值，不能补零后继续。")]
    spec = dict(skillkit.spec_by_key(MANIFEST, "fa_map_fraction"), **{"from": "measurements"})
    # The file is the input; skillkit checks its extreme voxel values and units.
    for value in (float(data.min()), float(data.max())):
        collected = skillkit.collect_measurements(
            [{"marker": spec["key"], "value": str(value), "unit": args.fa_unit}], {"inputs": [spec]})
        problems.extend(collected.problems)
    nonzero = data[data != 0]
    if nonzero.size == 0 or nonzero.std() == 0:
        problems.append(problem("empty", "FA 图为空或非零体素没有变化，无法按公开方法标准化。"))
    return (None if problems else data), problems


def infer(data, cache, explicit=None):
    import torch
    from weights import checkpoint
    from model import load_encoder
    model = load_encoder(checkpoint(cache, explicit))
    torch.set_num_threads(min(4, torch.get_num_threads()))
    with torch.inference_mode():
        vector = model(torch.from_numpy(normalize(data))[None, None]).squeeze(0).tolist()
    if len(vector) != LATENT_DIM or not np.isfinite(vector).all():
        raise RuntimeError("模型未返回完整、有限的 128 维表型。")
    return vector


def write_failure(out, problems):
    skillkit.write_problems(out, problems, TITLE, BOUNDARY)
    body = skillkit.problems_markdown(problems, TITLE, BOUNDARY).split("\n", 1)[1]
    (out / "report.md").write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--fa-map", type=Path)
    parser.add_argument("--fa-unit", default="1")
    parser.add_argument("--registered-mni", action="store_true")
    parser.add_argument("--age")
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--cache", type=Path, default=Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "longevity-skills" / "udr-wm")
    parser.add_argument("--checkpoint", type=Path, help="可选的已缓存作者权重；仍核对 SHA256")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "provenance.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    if args.age is not None:
        try:
            args.age = float(args.age)
        except ValueError:
            write_failure(args.out, [problem("not_numeric", "实足年龄必须是以岁为单位的数值。", "age")])
            return skillkit.EXIT_INPUT_PROBLEM
    data, problems = read_image(args)
    if problems:
        write_failure(args.out, problems)
        return skillkit.EXIT_INPUT_PROBLEM
    try:
        vector = infer(data, args.cache, args.checkpoint)
    except Exception as e:
        write_failure(args.out, [problem("model_unavailable", f"模型运行未完成：{e}。这是模型或运行环境问题，不需要重新测量。", "model")])
        return 2
    outputs = dict(zip((f"udip_fa_{i}" for i in range(LATENT_DIM)), vector))
    skillkit.write_result(args.out, MANIFEST, outputs)
    text = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
            "已从你的 FA 图提取 128 维白质影像表型。各维是模型坐标，没有统一的高低好坏方向，也不能换算为脑龄。",
            "尚未复现论文的影像到表型打印示例；结果保留为研究用暂定读出。", "",
            "没有计算正常范围、疾病概率或治疗目标。不同扫描仪与处理流程可能改变结果，不能直接比较。", ""]
    if args.age is not None:
        text += [f"实足年龄：{args.age:g} 岁（仅用于说明适用范围，不参与编码）。", ""]
        if not 40 <= args.age <= 80:
            text += ["你的年龄超出论文描述的 40–80 岁范围。", ""]
    text += ["| 维度（从 0 编号） | 表型值（无量纲） |", "|---|---:|"]
    text += [f"| {i} | {v:.8g} |" for i, v in enumerate(vector)]
    text += ["", f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(text), encoding="utf-8")
    (args.out / "provenance.json").write_text(json.dumps({"code_commit": CODE_COMMIT,
        "checkpoint_sha256": CHECKPOINT_SHA256, "normalization": "nonzero population mean/std applied to every voxel",
        "batchnorm": "all published running statistics retained; eval mode", "validation": "draft"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
