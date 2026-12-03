#!/usr/bin/env python3
"""Relative hazards from the published AZU1 continuous-beta Cox model."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COEFFICIENTS, DISCRETE, SCENARIO_NOTE, TITLE


def log_hazard_ratio(values, reference):
    return math.fsum(COEFFICIENTS[k] * (values[k] - reference[k])
                     for k in COEFFICIENTS)


def relative_hazard(values, reference):
    return math.exp(log_hazard_ratio(values, reference))


def collect(path, manifest, context, *, all_terms=False, partial=False):
    specs = [dict(s) for s in manifest["inputs"]
             if s["key"] in COEFFICIENTS and (all_terms or s["from"] == "measurements")]
    for spec in specs:
        spec["from"] = "measurements"
        spec["required"] = not partial
    local_manifest = dict(manifest, inputs=specs)
    try:
        found = skillkit.collect_file(path, local_manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return {}, [skillkit.Problem(context, context, "file", f"{context} 文件无法读取：{exc}")]
    problems = found.problems
    for name in found.unmatched:
        problems.append(skillkit.Problem(name, name, "unknown", f"不识别项目「{name}」，请使用清单里的名称。"))
    for key, allowed in DISCRETE.items():
        if key in found.values and found.values[key] not in allowed:
            problems.append(skillkit.Problem(key, key, "category", f"{key} 必须为允许范围内的整数，不能填 {found.values[key]:g}。"))
    for problem in problems:
        problem.key = f"{context}.{problem.key}"
        problem.message_zh = f"{context}：{problem.message_zh}"
    return found.values, problems


def scalar(raw, key, manifest):
    try:
        value = None if raw is None else skillkit.parse_number(raw)
    except (ValueError, TypeError):
        return None, [skillkit.Problem(key, key, "parse", f"{key} 需要有限数值，不能使用「{raw}」。")]
    return value, skillkit.check_scalar(manifest, key, value)


def levers(values, reference, targets, manifest):
    specs = {s["key"]: s for s in manifest["inputs"]}
    current = relative_hazard(values, reference)
    sensitivity = []
    for key, coefficient in COEFFICIENTS.items():
        row = {"key": key, "label_zh": specs[key]["label_zh"],
               "unit": specs[key]["unit"], "value": values[key],
               "log_hazard_per_unit": coefficient,
               "hazard_multiplier_per_unit": math.exp(coefficient)}
        if key not in DISCRETE:
            row["relative_hazard_derivative"] = current * coefficient
        else:
            row["note_zh"] = "离散变量；单位对比只适用于有效编码范围。"
        sensitivity.append(row)
    result = {"schema": "longevity-levers/1", "model": manifest["name"],
              "model_zh": TITLE, "current": {"relative_hazard": current},
              "reference": reference, "values": values,
              "sensitivity": sensitivity, "levers": [], "note_zh": SCENARIO_NOTE}
    for key, value in targets.items():
        changed = dict(values, **{key: value})
        hr = relative_hazard(changed, reference)
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
                                 "unit": specs[key]["unit"], "from": values[key], "to": value,
                                 "relative_hazard": hr, "relative_hazard_delta": hr - current,
                                 "hazard_ratio_vs_current": relative_hazard(changed, values)})
    if targets:
        changed = dict(values, **targets)
        hr = relative_hazard(changed, reference)
        result["targets"] = {"values": targets, "relative_hazard": hr,
                             "relative_hazard_delta": hr - current,
                             "hazard_ratio_vs_current": relative_hazard(changed, values)}
    return result


def report_text(values, reference, stage, scenarios, manifest):
    specs = {s["key"]: s for s in manifest["inputs"]}
    hr = scenarios["current"]["relative_hazard"]
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的模型对照", "",
             f"当前基线阶段：{'认知未受损（CU）' if stage == 'cu' else '轻度认知障碍（MCI）'}。",
             f"相对你指定的参照资料，模型危险比为 **{hr:.4g}**。参照资料的危险比定义为 1。",
             "这里的危险比比较随访中某一时点尚未进展者的瞬时发生率，不是累计发病人数之比或绝对发病概率。",
             "模型结局合并了 CU 进展至 MCI/AD 和 MCI 进展至 AD，未提供分阶段的独立预测方程。", "",
             "| 项目 | 当前资料 | 指定参照 | 单位 |", "|---|---:|---:|---|"]
    for key in COEFFICIENTS:
        lines.append(f"| {specs[key]['label_zh']} | {values[key]:g} | {reference[key]:g} | {specs[key]['unit']} |")
    lines += ["", "男性指示变量为 0=女性、1=男性；APOE ε4 为等位基因数。参照是你提供的资料，不是健康标准或人群平均值。",
              "", "## 适用范围", "",
              "这是老年人群中的探索性关联模型。研究主要分析非西班牙裔白人；尚不能据此声称适用于所有年龄或族群。",
              "只接受已质控、标准化的全血甲基化 β 值。处理方法或批次不同会影响可比性；本技能不处理原始芯片，也不校正批次。",
              "论文未公布用于个人绝对风险计算的基线生存函数，因此不输出几年内发病概率、风险等级或预计发病时间。",
              "逐项危险比已对过论文；完整个人预测和外部校准未被本技能验证。"]
    if scenarios["levers"]:
        lines += ["", "## 输入情境比较", "", SCENARIO_NOTE,
                  f"全部指定输入同时替换后，相对原参照的模型危险比为 {scenarios['targets']['relative_hazard']:.4g}；相对当前输入为 {scenarios['targets']['hazard_ratio_vs_current']:.4g}。",
                  "", "| 单项替换 | 原值 | 情境值 | 相对当前输入的危险比 |",
                  "|---|---:|---:|---:|"]
        for item in scenarios["levers"]:
            lines.append(f"| {item['label_zh']} | {item['from']:g} | {item['to']:g} | {item['hazard_ratio_vs_current']:.4g} |")
    lines += ["", f"边界: {BOUNDARY}"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--stage")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("problems.json", "result.json", "levers.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = collect(args.measurements, manifest, "measurements")
    reference, ref_problems = collect(args.reference, manifest, "reference", all_terms=True)
    problems += ref_problems
    age, age_problems = scalar(args.age, "age_years", manifest)
    problems += age_problems
    if age is not None:
        values["age_years"] = age
    sexes = {"female": 0, "f": 0, "女": 0, "male": 1, "m": 1, "男": 1}
    sex = sexes.get(str(args.sex).strip().lower())
    if sex is None:
        problems.append(skillkit.Problem("male_indicator", "性别", "missing" if args.sex is None else "category", "请提供 --sex female 或 male（女或男）。"))
    else:
        values["male_indicator"] = sex
        problems += skillkit.check_scalar(manifest, "male_indicator", sex)
    if args.stage not in ("cu", "mci"):
        problems.append(skillkit.Problem("baseline_stage", "基线认知阶段", "category", "请提供 --stage cu 或 mci；已确诊 AD 不属于该进展模型的基线人群。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, "targets", all_terms=True, partial=True)
        problems += target_problems
        if not targets and not target_problems:
            problems.append(skillkit.Problem("targets", "情境资料", "missing", "情境文件没有可用的输入行。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join([body[0], "", *paper_card_lines(), "", *body[2:]]) + "\n", encoding="utf-8")
        skillkit.write_result(args.out, manifest, {o["key"]: None for o in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM
    scenarios = levers(values, reference, targets, manifest)
    skillkit.write_result(args.out, manifest, {
        "relative_hazard": scenarios["current"]["relative_hazard"],
        "log_hazard_ratio": log_hazard_ratio(values, reference),
    })
    (args.out / "levers.json").write_text(json.dumps(scenarios, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (args.out / "report.md").write_text(report_text(values, reference, args.stage, scenarios, manifest), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
