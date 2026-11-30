"""TyG literal printed equation, draft interpretation; standard library only."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, INPUTS, INTERPRETATION_STATUS, POPULATION_AGE,
                     PUBLISHED_CUTOFF, SCENARIO_NOTE, tyg)

TITLE = "TyG 空腹血糖与甘油三酯指数"


def read_measurements(path, manifest, targets=False):
    spec = copy.deepcopy(manifest)
    if targets:
        for item in spec["inputs"]:
            item["required"] = False
    try:
        collected = skillkit.collect_file(path, spec)
    except (OSError, ValueError, TypeError) as exc:
        return skillkit.Collected(problems=[skillkit.Problem(
            "targets" if targets else "measurements", "输入表", "file",
            f"无法读取输入表：{exc}。请提供 marker,value,unit 列的 CSV。")])
    for name in collected.unmatched:
        collected.problems.append(skillkit.Problem("targets" if targets else "measurements",
            name, "unknown", f"未识别「{name}」，请只保留空腹血糖和甘油三酯。"))
    if targets and not collected.values and not collected.problems:
        collected.problems.append(skillkit.Problem("targets", "情景表", "missing", "情景表没有可计算的化验项。"))
    return collected


def levers(values, targets, manifest):
    score = tyg(values)
    specs = {s["key"]: s for s in manifest["inputs"]}
    result = {"schema": "longevity-levers/1", "model": "tyg_index", "model_zh": TITLE,
              "current": {"tyg_index": score}, "note_zh": SCENARIO_NOTE,
              "interpretation_status": INTERPRETATION_STATUS, "sensitivity": [], "levers": []}
    for key in INPUTS:
        result["sensitivity"].append({"key": key, "label_zh": specs[key]["label_zh"],
            "unit": specs[key]["unit"], "value": values[key],
            "score_per_unit": 1 / values[key], "modifiable": True})
    for key, value in targets.items():
        moved = tyg(dict(values, **{key: value}))
        result["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
            "unit": specs[key]["unit"], "from": values[key], "to": value,
            "tyg_index": moved, "tyg_delta": moved - score})
    if targets:
        moved = tyg(dict(values, **targets))
        result["targets"] = {"values": targets, "tyg_index": moved, "tyg_delta": moved - score}
    return result


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="可选，采样时年龄（岁），不进入公式")
    parser.add_argument("--sex", help="可选：female、male、other、unknown，不进入公式")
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
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
        except ValueError:
            problems.append(skillkit.Problem("age_years", "年龄", "parse", "年龄必须是以岁为单位的有限数值。"))
        else:
            problems.extend(skillkit.check_scalar(manifest, "age_years", age))
    if args.sex is not None and args.sex not in {"female", "male", "other", "unknown"}:
        problems.append(skillkit.Problem("sex", "性别", "category", "性别可填 female、male、other、unknown。"))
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
    score = tyg(values)
    scenario = levers(values, target_values, manifest)
    lines = header + ["## 你的结果", "", f"TyG 连续指数：**{score:.6f}**（仍在验证，不分档）。",
        "", f"论文的 {PUBLISHED_CUTOFF:.2f} 切点与印刷公式的尺度尚未对齐，本报告不将此值解释为胰岛素抵抗阳性或阴性。",
        "", "计算采用自然对数，除以 2 在对数括号内。只比较同一公式、相同单位和相近采样条件下的读数。",
        "", "需要同一次空腹采血的两项结果；研究采用隔夜空腹 10–12 小时。随机或餐后血糖不适用。",
        "", "研究来自墨西哥表观健康成人，含正常糖耐量和新发现糖调节异常者；排除妊娠及糖尿病、肾病、恶性肿瘤等慢性病，未在这些人群验证。"]
    if age is not None and not POPULATION_AGE[0] <= age <= POPULATION_AGE[1]:
        lines += ["", "你提供的年龄超出论文研究范围；该数值仅为公式运算，不能外推研究表现。"]
    elif age is None:
        lines += ["", "未提供年龄，未核对研究年龄范围；年龄不进入公式。"]
    lines += ["", "## 本次输入", "", "| 项目 | 数值 | 单位 |", "| --- | ---: | --- |"]
    for item in manifest["inputs"]:
        if item["key"] in values:
            lines.append(f"| {item['label_zh']} | {values[item['key']]:.8g} | {item['unit']} |")
    if target_values:
        moved = scenario["targets"]
        lines += ["", "## 输入情景", "", f"将指定输入替换为情景值后，指数为 {moved['tyg_index']:.6f}，变化为 {moved['tyg_delta']:+.6f}。"]
    lines += ["", SCENARIO_NOTE, "", f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, {"tyg_index": score, "interpretation_status": INTERPRETATION_STATUS})
    (args.out / "levers.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
