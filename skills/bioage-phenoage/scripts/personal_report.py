"""Single-person BioAge phenoage0 readout, with the released log1p CRP rule."""
import argparse
import csv
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (WEIGHTS, INTERCEPT, HAZARD_NUMERATOR, HAZARD_DENOMINATOR,
                     AGE_SCALE, AGE_SLOPE, AGE_INTERCEPT, TITLE, BOUNDARY)


def phenotypic_age(values):
    transformed = {**values, "crp_mg_dl": math.log1p(values["crp_mg_dl"])}
    xb = INTERCEPT + math.fsum(WEIGHTS[k] * transformed[k] for k in WEIGHTS)
    # H = exp(xb) * 1.51714 / 0.007692696; M = 1-exp(-H).
    # log(-0.0055305*log(1-M)) = log(0.0055305)+log(H).
    # Algebraic evaluation prevents M rounding to 1 at high inputs.
    log_h = xb + math.log(HAZARD_NUMERATOR / HAZARD_DENOMINATOR)
    return AGE_INTERCEPT + (math.log(AGE_SCALE) + log_h) / AGE_SLOPE


def outputs(values):
    age = phenotypic_age(values)
    return {"bioage_phenoage": age, "bioage_phenoage_advance": age - values["age"]}


def levers(values, targets, manifest):
    specs = {s["key"]: s for s in manifest["inputs"]}
    current = phenotypic_age(values)
    sensitivity = []
    for key, weight in WEIGHTS.items():
        slope = weight / AGE_SLOPE
        if key == "crp_mg_dl":
            slope /= 1 + values[key]
        sensitivity.append({"key": key, "label_zh": specs[key]["label_zh"],
                            "unit": specs[key]["unit"], "value": values[key],
                            "years_per_unit": slope, "modifiable": key != "age"})
    result = {
        "schema": "longevity-levers/1", "model": "bioage-phenoage",
        "model_zh": "BioAge 九项表型年龄（log1p CRP）",
        "current": {"phenoage": current, "phenoage_advance": current - values["age"], "age": values["age"]},
        "sensitivity": sensitivity, "levers": [],
        "note_zh": "目标由使用者提供；敏感度单位是每一个规范单位对应的模型岁数变化。情景保持年龄和其他输入不变，不是临床目标、治疗效果或寿命变化。",
    }
    for key, target in targets.items():
        moved = phenotypic_age({**values, key: target})
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
                                  "unit": specs[key]["unit"], "from": values[key], "to": target,
                                  "phenoage": moved, "phenoage_advance": moved - values["age"],
                                  "phenoage_delta": moved - current})
    if targets:
        together = phenotypic_age({**values, **targets})
        result["targets"] = {"values": targets, "phenoage": together,
                             "phenoage_advance": together - values["age"],
                             "phenoage_delta": together - current}
    return result


def collect(path, manifest, partial=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, csv.Error, AttributeError) as error:
        return {}, [skillkit.Problem("file", "目标表" if partial else "化验表", "file", f"无法读取表格：{error}")]
    problems = [p for p in collected.problems if not (partial and p.kind == "missing")]
    if partial:
        problems += [skillkit.Problem(name, name, "unknown", f"目标「{name}」不属于九项血检；年龄及其他指标不能作为目标。")
                     for name in collected.unmatched]
        if not collected.values and not problems:
            problems.append(skillkit.Problem("targets", "目标表", "missing", "目标表没有可读取的九项血检目标。"))
    return collected.values, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--biomarkers", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex", help="可选上下文，不进入公式")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = collect(args.biomarkers, manifest)
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, "age", age)
    except (ValueError, TypeError):
        age = None
        problems.append(skillkit.Problem("age", "实足年龄", "parse", "实足年龄必须是有限的数字，单位为岁。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, partial=True)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        rows = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join([rows[0], "", *paper_card_lines(), "", *rows[1:]]) + "\n", encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    values["age"] = age
    result = outputs(values)
    skillkit.write_result(args.out, manifest, result)
    scenarios = levers(values, targets, manifest)
    (args.out / "levers.json").write_text(json.dumps(scenarios, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    rows = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
            f"实足年龄：{age:g} 岁。",
            f"BioAge 表型年龄：{result['bioage_phenoage']:.2f} 岁。",
            f"表型年龄减实足年龄：{result['bioage_phenoage_advance']:+.2f} 岁。", "",
            "正值表示本模型读数高于实足年龄，负值表示低于实足年龄；单次差值不是每年的衰老速度。", "",
            "本次计算使用 log(1+CRP) 的九项基准版，尚未复现论文印出的个人算例。它不能直接替代其他 CRP 变换版本或 CALERIE 重拟合版的读数。", "",
            "## 本次输入", "", "指标 | 换算后数值 | 单位", "--- | ---: | ---"]
    for spec in skillkit.input_specs(manifest):
        rows.append(f"{spec['label_zh']} | {values[spec['key']]:g} | {spec['unit']}")
    rows += ["", "请核实九项指标来自同一次采血，并保留原报告的测量条件。作者 NHANES III 基准数据筛选空腹至少 8 小时者；非空腹测量不能视为同条件验证。模型基于美国 NHANES 数据；跨人群、跨仪器或急性疾病期间的数值不能直接解释为衰老改变。"]
    if age > 84:
        rows += ["", "本次年龄超过作者 NHANES III 基准子集的 84 岁上限，属于外推读数。"]
    if targets:
        rows += ["", "## 你提供的目标情景", "",
                 f"同时代入目标后的模型读数：{scenarios['targets']['phenoage']:.2f} 岁；变化 {scenarios['targets']['phenoage_delta']:+.2f} 岁。",
                 scenarios["note_zh"]]
    rows += ["", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(rows), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
