#!/usr/bin/env python3
"""Downstream Age Delta / Age Selta readout from compatible segment age estimates."""

from __future__ import annotations

import argparse
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (
    BASELINE_KEY, BOUNDARY, OUTPUT_KEYS, SEGMENTS, SELTA_CUTOFF_YEARS,
    STATUS_TEXT, STUDY_AGE_RANGE,
)

TITLE = "腰椎 Age Delta / Age Selta 差值报告"


def calculate(values: dict, age: float) -> dict:
    """Signed equations (8) and (9); no rounding before threshold comparison."""
    baseline = Decimal(str(values[BASELINE_KEY]))
    result = {"baseline_age_delta_years": float(baseline - Decimal(str(age)))}
    for segment in SEGMENTS:
        delta = Decimal(str(values[f"{segment}_predicted_age_years"])) - baseline
        if delta > SELTA_CUTOFF_YEARS:
            status = "above_positive_threshold"
        elif abs(delta) <= SELTA_CUTOFF_YEARS:
            status = "within_absolute_threshold"
        else:
            status = "negative_threshold_disagreement"
        result[f"{segment}_age_selta_years"] = float(delta)
        result[f"{segment}_absolute_selta_years"] = float(abs(delta))
        result[f"{segment}_threshold_status"] = status
    return result


def add_card(text: str) -> str:
    first, *rest = text.splitlines()
    return "\n".join([first, "", *paper_card_lines(), "", *rest]) + "\n"


def report(values: dict, age: float, result: dict) -> str:
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 本次结果", "",
             "输入应来自同一次检查、本文同一套方法的分节段预测；L1–L3 已由原报告或专业评估确认可作基线。",
             f"实足年龄：{age:g} 岁；L1–L3 预测年龄：{values[BASELINE_KEY]:g} 岁。",
             f"基线 Age Delta：{result['baseline_age_delta_years']:+.2f} 年（预测年龄减实足年龄）。", "",
             "| 节段 | 预测年龄（岁） | Age Selta（年，有符号） | 绝对差（年） | 阈值对照 |",
             "|---|---:|---:|---:|---|"]
    for s, label in SEGMENTS.items():
        lines.append(f"| {label} | {values[f'{s}_predicted_age_years']:g} | "
                     f"{result[f'{s}_age_selta_years']:+.2f} | "
                     f"{result[f'{s}_absolute_selta_years']:.2f} | "
                     f"{STATUS_TEXT[result[f'{s}_threshold_status']]} |")
    lines += ["", "Age Selta 是该节段预测年龄减 L1–L3 预测年龄；正值表示该节段估龄更大，负值表示更小。",
              "显示保留两位小数，阈值判断使用未舍入差值；恰好相差 3 年不算超过界限。", "",
              "## 如何理解", "",
              "这些年龄是影像模型的输出。差值不等于身体真实老了多少年，也不是个人未来患病的概率。",
              "论文以少量纵向病例作概念验证，尚不能证明该界限能预测腰痛或神经症状。",
              "方法段使用绝对差值界限，结果段图示使用正向差值界限；两者对明显负值的解释不同，本报告保留这一不确定性。",
              "若 L1–L3 有异常或能否用作基线尚不清楚，应先核对原影像评估；不能单凭 Age Delta 自动判定基线正常。"]
    if not STUDY_AGE_RANGE[0] <= age <= STUDY_AGE_RANGE[1]:
        lines.append(f"本次年龄超出论文样本年龄范围（{STUDY_AGE_RANGE[0]}–{STUDY_AGE_RANGE[1]} 岁），这里只展示算术差值，阈值适用性未经验证。")
    else:
        lines.append("研究来自中国临床中心，青少年和高龄组代表性较弱；其他人群的阈值适用性尚未确定。")
    lines += ["", f"边界: {BOUNDARY}"]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="检查时的实足年龄（岁）")
    parser.add_argument("--sex", help="可选上下文；不进入差值公式")
    parser.add_argument("--baseline-status", help="原报告或专业评估：normal、abnormal、unknown")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "problems.json").unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "预测年龄表", "format", f"无法读取预测年龄 CSV/TSV 表：{exc}。请提供 marker,value,unit 三列的文本表格。")])
    problems = list(collected.problems)
    age = None
    try:
        age = float(args.age) if args.age is not None else None
    except ValueError:
        problems.append(skillkit.Problem("age", "实足年龄", "number", "实足年龄必须是以岁表示的有限数值。"))
    else:
        problems += skillkit.check_scalar(manifest, "age", age)
    if args.baseline_status != "normal":
        problems.append(skillkit.Problem(
            "baseline_status", "L1–L3 基线资格", "missing" if args.baseline_status is None else "context",
            "L1–L3 尚未确认可作基线或已发现异常，本次不计算。请核对原报告或专业评估；只有明确可用时才填写 --baseline-status normal。不得根据年龄差自行推定。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(add_card(path.read_text(encoding="utf-8")), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {key: None for key in OUTPUT_KEYS})
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(collected.values, age)
    (args.out / "report.md").write_text(report(collected.values, age, result), encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
