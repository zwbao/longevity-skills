"""Four-variable KFRE report; all lab input parsing uses skillkit."""
import argparse
import copy
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, COEFFICIENTS, REGION_LABELS, SCALES,
                     SCENARIO_NOTE, SURVIVAL, linear_predictor, risks)

TITLE = "四变量肾衰竭风险估计（KFRE）"


def problem(key, label, kind, message):
    return skillkit.Problem(key, label, kind, message)


def read_measurements(path, manifest, targets=False):
    spec = copy.deepcopy(manifest)
    if targets:
        for item in spec["inputs"]:
            item["required"] = False
    try:
        collected = skillkit.collect_file(path, spec)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return skillkit.Collected(problems=[problem(
            "targets" if targets else "measurements", "输入文件", "file",
            f"无法读取输入表：{exc}。需要 item,value,unit 列的 CSV。")])
    if collected.values.get("egfr_ml_min_1_73m2", 0) >= 60:
        collected.problems.append(problem("egfr_ml_min_1_73m2", "eGFR", "population",
            "本论文仅适用于 eGFR <60 mL/min/1.73m²；不能计算 G1–G2 或超出范围的目标情景。"))
    if targets:
        for name in collected.unmatched:
            collected.problems.append(problem("targets", name, "unknown",
                f"情景表中的「{name}」不支持；仅接受 eGFR 和尿白蛋白/肌酐比，年龄、性别和地区固定。"))
        if not collected.values and not collected.problems:
            collected.problems.append(problem("targets", "情景表", "missing", "情景表没有可计算的化验项。"))
    return collected


def levers(values, targets, region, manifest):
    current = risks(values, region)
    specs = {s["key"]: s for s in manifest["inputs"]}
    result = {"schema": "longevity-levers/1", "model": "kfre-four-variable",
        "model_zh": TITLE, "region": region, "current": current,
        "sensitivity": [], "levers": [], "note_zh": SCENARIO_NOTE}
    # Derivatives are analytical; sex uses a finite 0 -> 1 model contrast.
    hazard_multiplier = math.exp(linear_predictor(values))
    for key in COEFFICIENTS:
        spec = specs.get(key, {"label_zh": "男性指示变量", "unit": "1"})
        row = {"key": key, "label_zh": spec["label_zh"], "unit": spec["unit"],
               "value": values[key], "modifiable": key not in ("age", "male")}
        if key == "male":
            female = risks(dict(values, male=0), region)
            male = risks(dict(values, male=1), region)
            row["method"] = "male_minus_female_model_contrast"
            for years in (2, 5):
                output = f"kidney_failure_{years}y_pct"
                row[f"risk_{years}y_percentage_points_per_unit"] = male[output] - female[output]
        else:
            derivative = COEFFICIENTS[key] / (values[key] if key == "uacr_mg_g" else SCALES[key])
            for years, s0 in SURVIVAL[region].items():
                hazard = -math.log(s0) * hazard_multiplier
                row[f"risk_{years}y_percentage_points_per_unit"] = 100 * math.exp(-hazard) * hazard * derivative
        result["sensitivity"].append(row)
    for key, target in targets.items():
        moved = risks(dict(values, **{key: target}), region)
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
            "unit": specs[key]["unit"], "from": values[key], "to": target, **moved,
            **{f"{output}_delta": value - current[output] for output, value in moved.items()}})
    if targets:
        moved = risks(dict(values, **targets), region)
        result["targets"] = {"values": targets, **moved,
            **{f"{output}_delta": value - current[output] for output, value in moved.items()}}
    return result


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--region", help="north-america 或 non-north-america；按适用医疗地区选择")
    parser.add_argument("--eligible", help="yes 表示已确认成人 CKD G3–G5、未透析或肾移植；不能由单次化验推断")
    parser.add_argument("--egfr-method", help="ckd-epi-2009；本技能仅复现研究使用的 eGFR 定义")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "problems.json", "result.json", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    collected = read_measurements(args.measurements, manifest)
    problems = list(collected.problems)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
    except ValueError:
        problems.append(problem("age", "年龄", "parse", "年龄需要以岁为单位的有限数值。"))
    else:
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    sexes = {"male": 1, "m": 1, "男": 1, "female": 0, "f": 0, "女": 0}
    male = sexes.get((args.sex or "").strip().casefold())
    if male is None:
        problems.append(problem("sex", "性别", "missing" if args.sex is None else "category",
            "需要论文编码所用性别：male/男 或 female/女；不能猜测。"))
    if args.region not in REGION_LABELS:
        problems.append(problem("region", "适用地区", "missing" if args.region is None else "category",
            "需要明确 north-america（北美）或 non-north-america（非北美）；不按语言或族裔推断。"))
    if args.eligible != "yes":
        problems.append(problem("eligible", "适用人群", "population",
            "需要确认已诊断 CKD G3–G5 且尚未透析或肾移植，才能设置 --eligible yes；单次 eGFR 降低不能完成此确认。"))
    if args.egfr_method != "ckd-epi-2009":
        problems.append(problem("egfr_method", "eGFR 方法", "population",
            "需要确认本次 eGFR 由 CKD-EPI 2009 肌酐方程得出（--egfr-method ckd-epi-2009）。本实现不将其他方程或方法未知的 eGFR 当作研究原始输入。"))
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
    values = dict(collected.values, age=age, male=male)
    outputs = risks(values, args.region)
    scenario = levers(values, target_values, args.region, manifest)
    lines = header + ["## 你的结果", "", REGION_LABELS[args.region] + "。", "",
        f"- 2 年肾衰竭风险估计：**{outputs['kidney_failure_2y_pct']:.2f}%**。",
        f"- 5 年肾衰竭风险估计：**{outputs['kidney_failure_5y_pct']:.2f}%**。", "",
        "这里的结局是接受透析或肾移植，不是单纯 eGFR 下降，也不是死亡风险。",
        "公式尚未复现论文印出的个人输入—预测值示例，结果为待验证的模型读出。", "",
        "该 Cox 方程没有显式纳入死亡竞争风险。地区校准不保证适合每个国家或每个人，尤其不能直接外推到肾脏替代治疗难以获得的人群。",
        "年龄系数为负不表示变老能保护肾脏；治疗选择和竞争事件都会影响这一结局。", "",
        "## 本次输入", "", "| 项目 | 数值 | 单位 |", "| --- | ---: | --- |",
        f"| 年龄 | {age:g} | 岁 |", f"| 性别 | {'男' if male else '女'} | — |"]
    for spec in skillkit.input_specs(manifest):
        lines.append(f"| {spec['label_zh']} | {values[spec['key']]:.8g} | {spec['unit']} |")
    lines += ["", "eGFR 方法：CKD-EPI 2009 肌酐方程。适用人群由输入确认，程序不诊断 CKD。"]
    if target_values:
        moved = scenario["targets"]
        lines += ["", "## 目标值情景", "",
            f"同时替换指定输入：2 年估计 {moved['kidney_failure_2y_pct']:.2f}%"
            f"（变化 {moved['kidney_failure_2y_pct_delta']:+.2f} 个百分点），"
            f"5 年估计 {moved['kidney_failure_5y_pct']:.2f}%"
            f"（变化 {moved['kidney_failure_5y_pct_delta']:+.2f} 个百分点）。"]
    lines += ["", SCENARIO_NOTE, "", f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, dict(outputs, calibration=args.region))
    (args.out / "levers.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
