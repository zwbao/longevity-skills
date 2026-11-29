"""Offline published-threshold lookup; does not execute the ClinicalAge model."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, CUTOFFS, GROUP_LABELS, INPUT_RANGES,
                     PRECISION_NOTE, TITLE)


def compute(values, age):
    if age not in CUTOFFS:
        raise ValueError("只接受附表列出的年龄节点，不插值或取整。")
    if len(values) != 1 or not set(values) <= set(INPUT_RANGES):
        raise ValueError("提供 ClinicalAge 年龄值或差值中的一项。")
    chronological = Decimal(str(age))
    if "clinicalage_gap_years" in values:
        gap = Decimal(str(values["clinicalage_gap_years"]))
        clinical = chronological + gap
    else:
        clinical = Decimal(str(values["clinicalage_years"]))
        gap = clinical - chronological
    if not gap.is_finite() or not clinical.is_finite():
        raise ValueError("ClinicalAge 必须是有限数值。")
    for key, value in (("clinicalage_years", clinical), ("clinicalage_gap_years", gap)):
        low, high = INPUT_RANGES[key]
        if not low <= value <= high:
            raise ValueError(f"{key} 超出输入核对范围 [{low}, {high}] 岁，请核对年龄值与差值是否混填。")
    cuts = tuple(Decimal(x) for x in CUTOFFS[age])
    group = 1 + sum(gap > cut for cut in cuts)
    return {
        "clinicalage_years": float(clinical), "clinicalage_gap_years": float(gap),
        "clinicalage_group": group, "clinicalage_group_label": GROUP_LABELS[group],
        "lower_cutoff_years": float(cuts[0]), "mean_cutoff_years": float(cuts[1]),
        "upper_cutoff_years": float(cuts[2]),
    }


def problem(key, message, kind="invalid"):
    return skillkit.Problem(key, key, kind, message)


def fail(out, manifest, issues):
    path = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    first, rest = path.read_text(encoding="utf-8").split("\n", 1)
    path.write_text(first + "\n\n" + "\n".join(paper_card_lines()) + "\n" + rest, encoding="utf-8")
    skillkit.write_result(out, manifest, {x["key"]: None for x in manifest["outputs"]})
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="该次 ClinicalAge 对应的实际年龄节点，单位岁")
    parser.add_argument("--sex", help="可选上下文；分档使用男女合并的切点")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    values, issues = {}, []
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values = collected.values
        issues.extend(collected.problems)
        for name in collected.unmatched:
            issues.append(problem("clinicalage", f"未识别项目「{name}」。只接受本论文 ClinicalAge 年龄值或差值，其他时钟不能替代。"))
    except (OSError, ValueError, UnicodeError, csv.Error, AttributeError) as exc:
        issues.append(problem("measurements", f"无法读取输入表：{exc}"))
    if not values:
        issues.append(problem("clinicalage", "缺少已有 ClinicalAge 年龄值或 ClinicalAge 差值（岁）；请提供原模型报告的一项结果，不用其他生物年龄代替。", "missing"))
    elif len(values) != 1:
        issues.append(problem("clinicalage", "年龄值与差值只能提供一项，以免来源或时间点混淆。"))
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        issues.extend(skillkit.check_scalar(manifest, "age_years", age))
        if age is not None and age not in CUTOFFS:
            issues.append(problem("age_years", "只支持 40、45、50、55、60、65 岁节点；其他年龄没有印出的切点，不取整或插值。", "not_applicable"))
    except (ValueError, TypeError):
        issues.append(problem("age_years", "实际年龄必须是有限数值，单位岁。"))
    if args.sex is not None and args.sex not in ("male", "female", "男", "女", "other", "unknown"):
        issues.append(problem("sex", "性别上下文接受 male/female/男/女/other/unknown。"))
    if issues:
        return fail(args.out, manifest, issues)
    try:
        result = compute(values, age)
    except ValueError as exc:
        return fail(args.out, manifest, [problem("clinicalage", str(exc))])
    skillkit.write_result(args.out, manifest, result)
    gap = result["clinicalage_gap_years"]
    lower, mean, upper = CUTOFFS[age]
    origin = "输入的 ClinicalAge 差值" if "clinicalage_gap_years" in values else "输入的 ClinicalAge 年龄值减去同次实际年龄"
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
             f"实际年龄节点：{age:g} 岁；ClinicalAge：{result['clinicalage_years']:.12g} 岁。",
             f"ClinicalAge 差值：{gap:.12g} 岁（{origin}）。",
             f"分档：第 {result['clinicalage_group']} 组，{result['clinicalage_group_label']}。",
             "这是相对英国 CPRD 同年龄节点分布的位置，组名不代表疾病诊断。负差值也可能属于相对年长组。",
             "", "## 本次采用的切点", "",
             "| 组别 | ClinicalAge 差值（岁） |", "| --- | --- |",
             f"| 1 | ≤ {lower} |", f"| 2 | > {lower} 且 ≤ {mean} |",
             f"| 3 | > {mean} 且 ≤ {upper} |", f"| 4 | > {upper} |", "",
             PRECISION_NOTE,
             "切点来自附表 23，按年龄区分、男女合并；没有中国人群的校准。单次结果不能判断随时间的衰老速度。",
             "该次原模型结果应仅使用截至该年龄节点的病历；不能把当前年龄值倒填到过去节点。",
             "", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
