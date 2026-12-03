#!/usr/bin/env python3
"""Compare a processed blood cg05917797 M-value with the printed WHIMS median."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (
    BOUNDARY, COMPARISON_LABELS, DERIVATION_AGES, INPUT_KEY, MEDIAN_M_VALUE,
)

TITLE = "cg05917797 血液甲基化研究中位数对照"


def compare(value: float) -> str:
    if value < MEDIAN_M_VALUE:
        return "below_printed_median"
    if value > MEDIAN_M_VALUE:
        return "above_printed_median"
    return "at_printed_median_unassigned"


def add_card(report: str) -> str:
    first, *rest = report.splitlines()
    return "\n".join([first, "", *paper_card_lines(), "", *rest]) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path, help="marker,value,unit 格式的血液甲基化 M 值表")
    parser.add_argument("--age", help="可选年龄，仅提示与研究人群的差异")
    parser.add_argument("--sex", help="可选 female/male/女/男/unknown；不改变中位数")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "problems.json").unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except OSError:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            INPUT_KEY, "血液cg05917797甲基化M值", "file",
            "测量文件无法读取；请提供可读取的 marker,value,unit 格式CSV文件。")])
    problems = list(collected.problems)

    age = None
    if args.age is not None:
        try:
            age = float(args.age)
        except ValueError:
            problems.append(skillkit.Problem("age", "实足年龄", "parse", "年龄应为以岁为单位的数值。"))
        else:
            problems.extend(skillkit.check_scalar(manifest, "age", age))
    sex = args.sex.casefold() if args.sex is not None else "unknown"
    if sex not in {"female", "male", "女", "男", "unknown"}:
        problems.append(skillkit.Problem("sex", "性别", "parse", "性别请填写 female、male、女、男或 unknown。"))

    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(add_card(path.read_text(encoding="utf-8")), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {o["key"]: None for o in manifest["outputs"]})
        print(path)
        return skillkit.EXIT_INPUT_PROBLEM

    value = collected.values[INPUT_KEY]
    side = compare(value)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 个人读出", "",
             f"你的血液 cg05917797 M 值为 {value:g}（无量纲）。",
             f"论文图 2 印出的中位数为 {MEDIAN_M_VALUE:g}；你的数值{COMPARISON_LABELS[side]}。"]
    if side == "at_printed_median_unassigned":
        lines.append("原文没有规定等于这个印出数值时归哪组，因此不归入图中的任何一组。")
    lines += ["", "## 如何理解", "",
              "图中的较低甲基化组呈现较低的无痴呆生存曲线；这是一项人群关联，不能据此给你标记临床高风险或低风险。",
              "这里比较的是论文印出且经过舍入的中位数，不能还原未舍入中位数附近的原始分组。",
              "本次输入必须是外周血中该位点、经与论文兼容的质控和预处理得到的 M 值。"
              "β 值、百分比、原始芯片强度、脑组织或其他组织的测量不能直接代入。",
              "论文中位数来自基线无痴呆的老年女性，主要为欧洲祖源；其他性别、年龄、祖源或检测流程的适用性尚不确定。"]
    if age is not None and not DERIVATION_AGES[0] <= age <= DERIVATION_AGES[1]:
        lines.append(f"你的年龄不在 WHIMS 入组年龄 {DERIVATION_AGES[0]}–{DERIVATION_AGES[1]} 岁内；此处仅作数值对照。")
    if sex in {"male", "男"}:
        lines.append("你提供的性别为男性；该中位数来自女性，不能作为男性的临床界值。")
    if age is None or sex == "unknown":
        lines.append("年龄或性别未提供，无法完整核对与中位数来源人群的差异。")
    lines += ["", f"边界：{BOUNDARY}"]
    path = args.out / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, {
        INPUT_KEY: value, "median_comparison": side,
    })
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
