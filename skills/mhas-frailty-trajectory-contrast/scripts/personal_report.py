"""Equal-time, equal-wealth fixed-effect contrasts; no absolute FI prediction."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE, AGE_TIME, BOUNDARY, CATEGORIES, INPUT_UNITS, INTERACTIONS,
                     MAIN, SCENARIO_NOTE, TARGET_KEYS, TITLE)


def components(values):
    time = values["time_years"]
    parts = {"age": (values["age"] - values["reference_age_years"]) * (AGE + AGE_TIME * time)}
    for key, terms in MAIN.items():
        parts[key] = terms[values[key]] + time * INTERACTIONS.get(key, {}).get(values[key], 0.0)
    return parts


def contrast(values):
    return sum(components(values).values())


def levers(values, targets):
    manifest = skillkit.load_manifest(__file__)
    specs = {s["key"]: s for s in manifest["inputs"]}
    current = contrast(values)
    sensitivity = []
    for key, unit in INPUT_UNITS.items():
        row = dict(key=key, label_zh=specs[key]["label_zh"], unit=unit, value=values[key])
        if key in CATEGORIES:
            row["alternatives"] = [
                {"to": level, "fi_contrast_delta": contrast(dict(values, **{key: level})) - current}
                for level in CATEGORIES[key] if level != values[key]]
        else:
            if key == "age":
                slope = AGE + AGE_TIME * values["time_years"]
            elif key == "reference_age_years":
                slope = -(AGE + AGE_TIME * values["time_years"])
            else:
                slope = AGE_TIME * (values["age"] - values["reference_age_years"])
                slope += sum(terms[values[k]] for k, terms in INTERACTIONS.items())
            row["fi_units_per_unit"] = slope
        sensitivity.append(row)
    result = {"schema": "longevity-levers/1", "model": "mhas_fi_contrast",
              "model_zh": TITLE, "current": {"fi_contrast": current},
              "sensitivity": sensitivity, "levers": [], "note_zh": SCENARIO_NOTE}
    for key, target in targets.items():
        if key not in TARGET_KEYS:
            raise ValueError(f"Unsupported target: {key}")
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
            "unit": INPUT_UNITS[key], "from": values[key], "to": target,
            "fi_contrast_delta": contrast(dict(values, **{key: target})) - current})
    if targets:
        together = contrast(dict(values, **targets))
        result["targets"] = {"values": targets, "fi_contrast": together,
                             "fi_contrast_delta": together - current}
    return result


def problem(key, message, kind="value"):
    return skillkit.Problem(key, key, kind, message)


def read_file(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return {}, [problem("file", f"无法读取输入表：{exc}", "file")]
    problems = list(collected.problems)
    problems.extend(problem(name, f"未识别的输入项：{name}，请核对字段名。", "unknown")
                    for name in collected.unmatched)
    for key, levels in CATEGORIES.items():
        if key in collected.values and collected.values[key] not in levels:
            problems.append(problem(key, f"{key} 必须为类别编码 {list(levels)} 中的一项。"))
    return collected.values, problems


def scalar(raw, key, manifest):
    if raw is None:
        return None, skillkit.check_scalar(manifest, key, None)
    try:
        value = float(raw)
    except ValueError:
        return None, [problem(key, f"{key} 必须是数值。", "parse")]
    return value, skillkit.check_scalar(manifest, key, value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="基线年龄，岁")
    parser.add_argument("--sex", help="male/female，或论文编码 1/2")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = read_file(args.measurements, manifest)
    age, age_problems = scalar(args.age, "age", manifest)
    problems.extend(age_problems)
    sex = {"male": 1, "female": 2, "男": 1, "女": 2, "1": 1, "2": 2}.get(
        str(args.sex).strip().lower())
    if sex is None:
        problems.append(problem("sex", "请提供论文性别编码：male/男/1 或 female/女/2。", "missing" if args.sex is None else "value"))
    values.update(age=age, sex=sex)
    targets = {}
    if args.targets is not None:
        target_manifest = copy.deepcopy(manifest)
        target_manifest["inputs"] = [s for s in target_manifest["inputs"] if s["key"] in TARGET_KEYS]
        for spec in target_manifest["inputs"]:
            spec["required"] = False
        targets, target_problems = read_file(args.targets, target_manifest)
        problems.extend(target_problems)
        if not targets and not target_problems:
            problems.append(problem("targets", "目标表没有可计算的目标值。", "missing"))
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = report.read_text(encoding="utf-8").splitlines()[2:]
        report.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", *body]) + "\n", encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    output = contrast(values)
    sex_gap = MAIN["sex"][2] + INTERACTIONS["sex"][2] * values["time_years"]
    skillkit.write_result(args.out, manifest, {"fi_contrast": output, "female_male_gap": sex_gap})
    scenarios = levers(values, targets)
    (args.out / "levers.json").write_text(json.dumps(scenarios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    labels = {s["key"]: s["label_zh"] for s in manifest["inputs"]}
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的模型差值", "",
             f"基线年龄 {age:g} 岁；参照基线年龄 {values['reference_age_years']:g} 岁；两者均在基线后 {values['time_years']:g} 年比较。",
             "参照人：男性、与您财富相同、高中以下学历、城市居住、无每周至少三次剧烈活动、从不吸烟、不饮酒、健康自评极好、无政府医保、认知正常。这是数学参照组合，不是健康目标。",
             f"您的资料相对上述参照组合：**{output:+.5f} FI 单位**（正值表示模型估计更高，负值更低）。",
             "这不是实测 FI，也不是从现在起预计增加的衰弱值。比较固定基线资料，不能把未来年龄再次加到基线年龄上。",
             f"相同年龄、财富及健康资料下，女性减男性的模型差值：{sex_gap:.5f} FI 单位。", "",
             "| 输入部分 | 对差值的贡献（FI 单位） |", "|---|---:|"]
    lines.extend(f"| {labels[key]} | {value:+.5f} |" for key, value in components(values).items())
    lines += ["", SCENARIO_NOTE, "墨西哥队列之外的人群尚未验证；不生成个体置信区间，也不将差值限制到 0–1。"]
    if targets:
        lines += ["", f"同时替换所填目标后，相对相同参照组合的差值：{scenarios['targets']['fi_contrast']:+.5f} FI 单位；相对当前模型结果变化 {scenarios['targets']['fi_contrast_delta']:+.5f}。"]
    lines += ["", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
