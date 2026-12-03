"""Relative odds only: intercept cancels in an explicit profile contrast."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (MODELS, CATEGORIES, MODEL_KEYS, TARGET_KEYS, BOUNDARY, MODEL_NOTE)

TITLE = "晚期心肾代谢综合征的相对优势比"


def term_logs(values, cohort, reference_age, reference_bmi):
    model = MODELS[cohort]
    terms = {}
    for key in MODEL_KEYS:
        coefficient = model[key]
        if isinstance(coefficient, tuple):
            terms[key] = math.log(coefficient[int(values[key])])
        else:
            reference = reference_age if key == "age" else reference_bmi if key == "bmi_kg_m2" else 0
            terms[key] = math.log(coefficient) * (values[key] - reference)
    return terms


def calculate(values, cohort, reference_age, reference_bmi):
    log_or = math.fsum(term_logs(values, cohort, reference_age, reference_bmi).values())
    return {"relative_odds": math.exp(log_or), "log_relative_odds": log_or,
            "cohort": MODELS[cohort]["label"]}


def levers(values, cohort, reference_age, reference_bmi, targets, manifest):
    current = calculate(values, cohort, reference_age, reference_bmi)
    specs = {s["key"]: s for s in manifest["inputs"]}
    sensitivity = []
    for key in MODEL_KEYS:
        item = {"key": key, "label_zh": specs[key]["label_zh"], "value": values[key],
                "unit": specs[key].get("unit", "1"), "target_allowed": key in TARGET_KEYS}
        if key in CATEGORIES:
            item["kind"] = "categorical_contrasts"
            item["contrasts"] = []
            for value, label in enumerate(CATEGORIES[key]):
                moved = calculate(dict(values, **{key: value}), cohort, reference_age, reference_bmi)
                item["contrasts"].append({"to": value, "label_zh": label,
                    "relative_odds_vs_current": math.exp(moved["log_relative_odds"] - current["log_relative_odds"])})
        else:
            item["kind"] = "continuous_derivative"
            item["log_odds_per_unit"] = math.log(MODELS[cohort][key])
            item["relative_odds_per_unit"] = current["relative_odds"] * item["log_odds_per_unit"]
        sensitivity.append(item)
    out = {"schema": "longevity-levers/1", "model": "advanced_ckm_relative_odds",
           "model_zh": TITLE, "cohort": cohort, "current": current,
           "reference": {"age": reference_age, "bmi_kg_m2": reference_bmi,
                         **{k: 0 for k in CATEGORIES}},
           "sensitivity": sensitivity, "levers": [], "note_zh": BOUNDARY}
    if targets:
        def comparison(moved):
            result = calculate(moved, cohort, reference_age, reference_bmi)
            return {"outputs": result,
                    "relative_odds_vs_current": math.exp(result["log_relative_odds"] - current["log_relative_odds"]),
                    "change": {"relative_odds": result["relative_odds"] - current["relative_odds"]}}
        for key, target in targets.items():
            out["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
                                  "from": values[key], "to": target,
                                  **comparison(dict(values, **{key: target}))})
        out["targets"] = {"values": targets, **comparison(dict(values, **targets))}
    return out


def problem(key, message, kind="input"):
    return skillkit.Problem(key, key, kind, message)


def read_csv(path, manifest, partial=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem("file", f"无法读取输入表：{exc}", "file")]
    issues = [p for p in collected.problems if not (partial and p.kind == "missing")]
    for name in collected.unmatched:
        issues.append(problem(name, f"未识别字段「{name}」，请使用清单中的名称。"))
    for key, value in collected.values.items():
        if key in CATEGORIES and value not in range(len(CATEGORIES[key])):
            issues.append(problem(key, f"{key} 必须是完整的类别整数，不能是 {value}。"))
    if partial:
        for key in collected.values:
            if key not in TARGET_KEYS:
                issues.append(problem(key, f"目标仅接受BMI、吸烟和饮酒类别；不能更改 {key}。"))
        if not collected.values:
            issues.append(problem("targets", "目标表为空或没有可识别的目标。"))
    return collected.values, issues


def scalar(raw, key, manifest):
    if raw is None:
        return None, skillkit.check_scalar(manifest, key, None)
    try:
        value = skillkit.parse_number(raw)
    except ValueError:
        return None, [problem(key, f"{key} 必须是有限数值，收到「{raw}」。", "parse")]
    return value, skillkit.check_scalar(manifest, key, value)


def with_card(body):
    return "\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]) + "\n"


def render(values, cohort, reference_age, reference_bmi, result, lever_data, manifest):
    labels = {s["key"]: s["label_zh"] for s in manifest["inputs"]}
    rows = ["## 你的情景", "", f"采用：{MODELS[cohort]['label']}。", "",
            f"参照人：年龄 {reference_age:g} 岁、BMI {reference_bmi:g} kg/m²；女、已婚、教育类别 >=primary high school、不吸烟、不饮酒。",
            "参照年龄与BMI是你指定的比较值，不代表健康目标或普通人的平均水平。", "",
            "| 输入 | 你的资料 | 相对参照的单项倍数 |", "| --- | --- | --- |"]
    terms = term_logs(values, cohort, reference_age, reference_bmi)
    for key in MODEL_KEYS:
        shown = CATEGORIES[key][int(values[key])] if key in CATEGORIES else f"{values[key]:g}"
        if key == "age":
            shown += " 岁"
        elif key == "bmi_kg_m2":
            shown += " kg/m²"
        rows.append(f"| {labels[key]} | {shown} | {math.exp(terms[key]):.6g} |")
    rows += ["", f"联合相对优势比：**{result['relative_odds']:.6g}**（你的情景 / 上述参照）。",
             "优势是患病概率与未患病概率的比；优势比不能直接当作概率比，也不能换成患病百分比。",
             "这些是各队列基线时晚期CKM（3–4期）的关联，不是未来进展速度。", "", MODEL_NOTE,
             "未提供模型截距及系数协方差，因此不计算绝对概率或联合置信区间。",
             "教育类别沿用原文标签；既往吸烟类别按S1–S3的Ex-smoker对应S5的Ever Smoking。调查未给吸烟量、戒烟时长或饮酒频次阈值。"]
    if "targets" in lever_data:
        rows += ["", "## 目标情景", "", "参照人保持不变；以下只改变目标表列出的变量。", ""]
        for lever in lever_data["levers"]:
            key = lever["key"]
            before, after = lever["from"], lever["to"]
            if key in CATEGORIES:
                before, after = CATEGORIES[key][int(before)], CATEGORIES[key][int(after)]
            rows.append(f"- {labels[key]}：{before} → {after}；单独变化后 / 当前的模型优势比 {lever['relative_odds_vs_current']:.6g}。")
        target = lever_data["targets"]
        rows += ["", f"全部目标同时代入：相对固定参照 {target['outputs']['relative_odds']:.6g}；相对当前 {target['relative_odds_vs_current']:.6g}。",
                 "目标由你提供，不是建议；模型差异不能当作减重、戒烟或改变饮酒后的实际收益。"]
    rows += ["", f"边界：{BOUNDARY}"]
    return with_card("\n".join(rows))


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    for flag in ("measurements", "targets", "out"):
        parser.add_argument("--" + flag, type=Path, default=Path("out") if flag == "out" else None)
    for flag in ("age", "sex", "cohort", "reference-age", "reference-bmi"):
        parser.add_argument("--" + flag)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "levers.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, issues = read_csv(args.measurements, manifest)
    argument_values = {}
    for key, raw in (("age", args.age), ("reference_age", args.reference_age),
                     ("reference_bmi_kg_m2", args.reference_bmi)):
        value, errors = scalar(raw, key, manifest)
        argument_values[key] = value
        issues += errors
    sex = {"female": 0, "male": 1, "女": 0, "男": 1}.get((args.sex or "").lower())
    if sex is None:
        issues.append(problem("sex", "缺少或无法识别性别；请填female/女或male/男。"))
    if args.cohort not in MODELS:
        issues.append(problem("cohort", "请明确选择chns、charls或clhls队列。"))
    else:
        minimum = MODELS[args.cohort]["min_age"]
        for key in ("age", "reference_age"):
            value = argument_values[key]
            if value is not None and value < minimum:
                issues.append(problem(key, f"所选队列要求本人及参照年龄均至少{minimum}岁。", "population"))
    targets = {}
    if args.targets is not None:
        targets, errors = read_csv(args.targets, manifest, partial=True)
        issues += errors
    if issues:
        path = skillkit.write_problems(args.out, issues, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text(with_card(body), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    values.update(age=argument_values["age"], sex=sex)
    reference_age = argument_values["reference_age"]
    reference_bmi = argument_values["reference_bmi_kg_m2"]
    result = calculate(values, args.cohort, reference_age, reference_bmi)
    lever_data = levers(values, args.cohort, reference_age, reference_bmi, targets, manifest)
    skillkit.write_result(args.out, manifest, result)
    (args.out / "levers.json").write_text(json.dumps(lever_data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (args.out / "report.md").write_text(render(values, args.cohort, reference_age, reference_bmi, result, lever_data, manifest), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
