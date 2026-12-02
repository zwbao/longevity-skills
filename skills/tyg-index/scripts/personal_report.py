"""Literal printed TyG formula with diagnostic classification withheld."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, REPORTED_CUTOFF, SCENARIO_NOTE, tyg_literal

TITLE = "TyG 指数：原文公式读出（待验证）"


def read_measurements(path, manifest, targets=False):
    spec = copy.deepcopy(manifest)
    if targets:
        for item in spec["inputs"]:
            item["required"] = False
    try:
        collected = skillkit.collect_file(path, spec)
    except (OSError, ValueError, TypeError) as exc:
        return skillkit.Collected(problems=[skillkit.Problem(
            "targets" if targets else "measurements", "输入文件", "file",
            f"无法读取输入表：{exc}。请提供 marker,value,unit 列的 CSV。")])
    if targets:
        for name in collected.unmatched:
            collected.problems.append(skillkit.Problem("targets", name, "unknown", f"情景表中「{name}」不是可替换的空腹化验项。"))
        if not collected.values and not collected.problems:
            collected.problems.append(skillkit.Problem("targets", "情景表", "missing", "情景表没有可计算的空腹化验项。"))
    return collected


def levers(values, targets, manifest):
    score = tyg_literal(values)
    specs = {s["key"]: s for s in manifest["inputs"] if s["from"] == "measurements"}
    result = {"schema": "longevity-levers/1", "model": "tyg_literal_index",
              "model_zh": TITLE, "current": {"tyg_literal_index": score},
              "note_zh": SCENARIO_NOTE, "sensitivity": [], "levers": []}
    for key, spec in specs.items():
        result["sensitivity"].append({"key": key, "label_zh": spec["label_zh"],
            "unit": spec["unit"], "value": values[key], "score_per_unit": 1 / values[key],
            "modifiable": True})
    for key, value in targets.items():
        moved = tyg_literal(dict(values, **{key: value}))
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
            "unit": specs[key]["unit"], "from": values[key], "to": value,
            "tyg_literal_index": moved, "tyg_literal_delta": moved - score})
    if targets:
        moved = tyg_literal(dict(values, **targets))
        result["targets"] = {"values": targets, "tyg_literal_index": moved,
                             "tyg_literal_delta": moved - score}
    return result


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="采样时年龄，岁；原研究范围内才运行")
    parser.add_argument("--fasting-hours", help="本次采血前已空腹的小时数，不是禁食建议")
    parser.add_argument("--targets", type=Path, help="数学情景的化验值 CSV")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "problems.json", "result.json", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    collected = read_measurements(args.measurements, manifest)
    problems = list(collected.problems)
    context = {}
    for key, label, raw in [("age_years", "实足年龄", args.age),
                            ("fasting_hours", "采血前空腹时长", args.fasting_hours)]:
        try:
            value = skillkit.parse_number(raw) if raw is not None else None
        except ValueError:
            problems.append(skillkit.Problem(key, label, "parse", f"{label}必须是有限数值。"))
        else:
            problems.extend(skillkit.check_scalar(manifest, key, value))
            context[key] = value
    target_values = {}
    if args.targets is not None:
        target = read_measurements(args.targets, manifest, targets=True)
        problems.extend(target.problems)
        target_values = target.values
    header = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = skillkit.problems_markdown(problems, TITLE, BOUNDARY).split("\n", 2)[2]
        (args.out / "report.md").write_text("\n".join(header) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    values = collected.values
    score = tyg_literal(values)
    scenario = levers(values, target_values, manifest)
    lines = header + ["## 你的结果", "", f"原文公式数值：**{score:.6g}**。",
        "", "此数值尚未复现论文个人算例；仅作公式读出，不能判断正常、异常或是否有胰岛素抵抗。",
        "", f"本报告不使用 {REPORTED_CUTOFF:g} 切点分档：论文印出的公式与表格和切点量级不一致，不能直接比较。",
        "", "原研究对象为墨西哥表面健康成人，排除妊娠、已知糖尿病、肾病和恶性肿瘤等；本次结果不代表这些人群的临床验证。",
        "", "## 本次输入", "", "| 项目 | 数值 | 单位 |", "| --- | ---: | --- |"]
    all_values = dict(values, **context)
    for spec in manifest["inputs"]:
        lines.append(f"| {spec['label_zh']} | {all_values[spec['key']]:.8g} | {spec['unit']} |")
    if target_values:
        moved = scenario["targets"]
        lines += ["", "## 输入情景", "", f"替换为指定化验值后的公式数值为 {moved['tyg_literal_index']:.6g}，变化为 {moved['tyg_literal_delta']:+.6g}。"]
    lines += ["", SCENARIO_NOTE, "", f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, {"tyg_literal_index": score,
        "classification_status": "withheld_formula_cutoff_mismatch"})
    (args.out / "levers.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
