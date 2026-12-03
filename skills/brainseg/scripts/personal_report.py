"""Local BrainSeg tissue inference and physical-volume reporting.

The Docker runtime is the author's published implementation. This module does
not retrain, approximate, or substitute a different segmentation model.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import nibabel as nib
import numpy as np

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, IMAGE, MM3_PER_ML, NIFTI_UNITS, TITLE,
                     TISSUE_LABELS, UNIT_TO_MM, UPSTREAM_COMMIT)


class InputProblem(ValueError):
    pass


def read_image(path: Path, spatial_unit=None):
    path = Path(path)
    if not path.is_file() or not str(path).endswith((".nii", ".nii.gz")):
        raise InputProblem("需要可读取的三维 NIfTI 文件（.nii 或 .nii.gz），不能用截图、PDF 或 DICOM 文件代替。")
    try:
        image = nib.load(path)
        data = image.get_fdata(dtype=np.float32)
        header_unit = image.header.get_xyzt_units()[0]
    except Exception as exc:
        raise InputProblem(f"NIfTI 文件无法读取：{type(exc).__name__}。") from exc
    if data.ndim != 3 or not data.size or not np.all(np.isfinite(data)):
        raise InputProblem("需要非空、三维且不含缺失值或无穷值的影像。")
    if header_unit == "unknown":
        if spatial_unit not in UNIT_TO_MM:
            raise InputProblem("NIfTI 未注明空间单位；请核对原始影像元数据后用 --spatial-unit mm 或 m 明确提供，不能按文件名猜测。")
        unit = spatial_unit
    else:
        unit = NIFTI_UNITS.get(header_unit)
        if unit is None:
            raise InputProblem(f"当前不支持空间单位 {header_unit}；请由影像工具明确转换为 mm 后提供。")
        if spatial_unit is not None and spatial_unit != unit:
            raise InputProblem("提供的空间单位与 NIfTI 头信息冲突；请核对影像，不自动覆盖。")
    affine = np.asarray(image.affine, dtype=float)
    if not np.all(np.isfinite(affine)):
        raise InputProblem("NIfTI 空间矩阵含无效值。")
    volume_mm3 = abs(float(np.linalg.det(affine[:3, :3]))) * UNIT_TO_MM[unit] ** 3
    if not math.isfinite(volume_mm3) or volume_mm3 <= 0:
        raise InputProblem("NIfTI 空间矩阵不可逆，无法确定体素体积。")
    return image, data, volume_mm3


def measure_tissues(path: Path, spatial_unit=None):
    _image, data, voxel_mm3 = read_image(path, spatial_unit)
    labels = np.unique(data)
    if not np.all(np.isin(labels, [0, *TISSUE_LABELS])):
        raise InputProblem("需要 BrainSeg 的组织标签图：0 为背景、1 为脑脊液、2 为灰质、3 为白质；不接受原始影像、概率图或脑区分割图。")
    if not np.any(data):
        raise InputProblem("分割图全为背景，没有可统计的脑组织；请检查模型输入和输出。")
    values = {key: float(np.count_nonzero(data == label) * voxel_mm3 / MM3_PER_ML)
              for label, key in TISSUE_LABELS.items()}
    values["segmented_volume_ml"] = sum(values.values())
    return values


def run_model(source: Path, out: Path, device: str, spatial_unit=None):
    """Stage one skull-stripped T1w scan; keep original inputs untouched."""
    image, data, _voxel = read_image(source, spatial_unit)
    if not np.any(data):
        raise InputProblem("T1 加权影像全为零，不能进行分割。")
    if shutil.which("docker") is None:
        raise RuntimeError("未安装 Docker；影像推理需要作者的 BrainSeg v1 镜像，也可提供已有的 BrainSeg 组织分割图。")
    stage = Path(tempfile.mkdtemp(prefix="brainseg-", dir=out)).resolve()
    if ":" in str(stage):
        raise InputProblem("输出目录路径不能包含冒号（Docker 挂载路径限制）。")
    subject = stage / "subject"
    subject.mkdir()
    # Normalize physical coordinates to mm before ANTs preprocessing, including
    # translation. Many imaging tools otherwise treat metre coordinates as mm.
    header_unit = NIFTI_UNITS.get(image.header.get_xyzt_units()[0], spatial_unit)
    affine_mm = image.affine.copy()
    affine_mm[:3, :] *= UNIT_TO_MM[header_unit]
    staged_image = nib.Nifti1Image(data, affine_mm)
    staged_image.header.set_xyzt_units("mm")
    nib.save(staged_image, subject / "brain.nii.gz")
    log_path = out / "inference.log"
    commands = []
    def invoke(command):
        commands.append(command)
        with log_path.open("a", encoding="utf-8") as log:
            log.write("\n" + json.dumps(command, ensure_ascii=False) + "\n")
            log.flush()
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    try:
        exists = subprocess.run(["docker", "image", "inspect", IMAGE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if exists.returncode:
            invoke(["docker", "pull", IMAGE])
        base = ["docker", "run", "--rm", "--network", "none"]
        if device == "cuda":
            base += ["--gpus", "all"]
        base += ["-v", f"{stage}:/workspace/data", IMAGE]
        invoke([*base, "preprocess", "--input", "/workspace/data"])
        invoke([*base, "tissue", "--input", "/workspace/data", "--device", device])
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("作者模型运行未完成；请查看 inference.log。未生成个人体积结果。") from exc
    predicted = stage / "work/tissue/subject/pred_tissue.nii.gz"
    if not predicted.is_file():
        raise RuntimeError("作者模型未生成文档约定的 pred_tissue.nii.gz；请查看 inference.log。")
    # v1 preprocess uses the bundled MNI152_T1_1mm_Brain template (README_v1).
    # The upstream Nifti1Image writer may omit xyzt_units. This fallback applies
    # ONLY to our freshly generated output, never an arbitrary user mask.
    values = measure_tissues(predicted, "mm")
    provenance = {"mode": "inference", "image": IMAGE, "documentation_commit": UPSTREAM_COMMIT,
                  "commands": commands, "prediction": str(predicted),
                  "spatial_unit_source": "BrainSeg Docker v1 MNI152 1 mm template",
                  "metadata": "作者镜像自动生成通用元数据；本报告 --age/--sex 仅作记录，不写入模型提示词。"}
    return values, provenance


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--image", type=Path, help="已去颅骨的单人 T1w NIfTI")
    parser.add_argument("--tissue-map", type=Path, help="已有的 BrainSeg 组织标签图")
    parser.add_argument("--skull-stripped", action="store_true", help="确认输入已去颅骨；--image 时必需")
    parser.add_argument("--spatial-unit", help="仅用于缺失的空间单位：mm 或 m")
    parser.add_argument("--age", help="出生后年龄，单位岁；可选，只作报告背景")
    parser.add_argument("--sex", help="可选，只作报告背景")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = skillkit.load_manifest(__file__)
    empty = {s["key"]: None for s in manifest["outputs"]}
    problems = []
    if bool(args.image) == bool(args.tissue_map):
        problems.append(skillkit.Problem("image", "脑影像", "missing", "请提供 --image 或 --tissue-map 中的一项，且只提供一项。"))
    if args.image and not args.skull_stripped:
        problems.append(skillkit.Problem("image", "脑影像", "preprocessing", "输入须先完成去颅骨；确认后加 --skull-stripped，不能直接把带颅骨的 MRI 当作脑图。"))
    if args.spatial_unit not in (None, "mm", "m"):
        problems.append(skillkit.Problem("spatial_unit", "空间单位", "unit", "空间单位只接受 mm 或 m。"))
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, "age", age)
        except (ValueError, TypeError):
            problems.append(skillkit.Problem("age", "出生后年龄", "invalid", "年龄须为有限数值，单位为岁。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    def fail(items, exit_code):
        skillkit.write_problems(args.out, items, TITLE, BOUNDARY)
        skillkit.write_result(args.out, manifest, empty)
        (args.out / "provenance.json").unlink(missing_ok=True)
        body = ["## 输入或运行问题", "", *[f"- {p.message_zh}" for p in items], "", "本次没有生成个人体积结果。", "", BOUNDARY, ""]
        (args.out / "report.md").write_text("\n".join(card + body), encoding="utf-8")
        return exit_code
    if problems:
        return fail(problems, skillkit.EXIT_INPUT_PROBLEM)
    try:
        if args.tissue_map:
            values = measure_tissues(args.tissue_map, args.spatial_unit)
            provenance = {"mode": "existing_tissue_map", "source": str(args.tissue_map.resolve()),
                          "spatial_unit_override": args.spatial_unit,
                          "model_execution": "未在本次报告运行模型；需由提供者确认此图来自 BrainSeg。"}
        else:
            values, provenance = run_model(args.image, args.out, args.device, args.spatial_unit)
    except InputProblem as exc:
        return fail([skillkit.Problem("image", "脑影像", "invalid", str(exc))], skillkit.EXIT_INPUT_PROBLEM)
    except RuntimeError as exc:
        return fail([skillkit.Problem("runtime", "模型运行环境", "runtime", str(exc))], 1)
    provenance.update({"age_years": age, "sex": args.sex, "validation": "draft"})
    (args.out / "problems.json").unlink(missing_ok=True)
    skillkit.write_result(args.out, manifest, values)
    (args.out / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    body = ["## 个人结果", "", "| 分割范围 | 体积（mL） |", "|---|---:|"]
    for spec in manifest["outputs"]:
        body.append(f"| {spec['label_zh']} | {values[spec['key']]:.3f} |")
    body += ["", "体积按标签体素数乘以空间矩阵确定的体素体积计算。总量为上述三类之和，含脑脊液，不等同于脑实质体积或经验证的颅内容积。",
             "灰质和白质按全分割图统计，包含模型标注的小脑等结构；不是论文图 7 排除小脑、脑干等后的大脑区域体积。",
             "", "## 如何理解", "", "本技能待复现论文数值示例。没有提供同龄正常范围、脑龄、萎缩分级或病灶判断；年龄和性别如有提供，仅作为报告背景。",
             "请核对分割图是否覆盖正确的脑组织，尤其是低分辨率、异常结构和明显病变的影像。多次比较还需保持采集和处理流程一致。",
             "", BOUNDARY, ""]
    (args.out / "report.md").write_text("\n".join(card + body), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
