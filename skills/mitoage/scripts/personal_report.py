#!/usr/bin/env python3
"""Literal published linear model on QC-completed natural-log RFU inputs."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, INTERCEPT, MALE_WEIGHT, OBSERVED_AGES, TITLE, WEIGHTS


def compute(values, sex):
    return math.fsum([INTERCEPT, MALE_WEIGHT if sex == "male" else 0.0,
                      *(WEIGHTS[key] * values[key] for key in WEIGHTS)])


def levers(values, sex, targets, manifest):
    specs = {s["key"]: s for s in skillkit.input_specs(manifest)}
    current = compute(values, sex)
    result = {
        "schema": "longevity-levers/1", "model": "mitoage_score",
        "model_zh": "MitoAge 线性评分（暂定）",
        "current": {"mitoage_score": current},
        "sensitivity": [
            {"key": key, "label_zh": specs[key]["label_zh"], "unit": "1",
             "value": values[key], "score_per_unit": weight}
            for key, weight in WEIGHTS.items()
        ],
        "levers": [],
        "note_zh": "变化只表示模型算术；蛋白不是已证实可安全操控的治疗靶点。目标值须与当前值使用相同自然对数尺度。性别和年龄不是目标项。",
    }
    for key, target in targets.items():
        moved = dict(values, **{key: target})
        result["levers"].append({
            "key": key, "label_zh": specs[key]["label_zh"], "unit": "1",
            "from": values[key], "to": target,
            "mitoage_score": compute(moved, sex),
            "mitoage_score_delta": WEIGHTS[key] * (target - values[key]),
        })
    if targets:
        together = dict(values, **targets)
        result["targets"] = {
            "values": targets, "mitoage_score": compute(together, sex),
            "mitoage_score_delta": math.fsum(WEIGHTS[k] * (v - values[k]) for k, v in targets.items()),
        }
    return result


def collect(path, manifest, targets=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, AttributeError) as error:
        return {}, [skillkit.Problem("file", "目标表" if targets else "测量表", "file", f"无法读取表格：{error}")]
    problems = [p for p in collected.problems if not (targets and p.kind == "missing")]
    if targets:
        if collected.unmatched:
            problems.append(skillkit.Problem("targets", "目标表", "unknown", "目标表包含未识别项目：" + "、".join(collected.unmatched)))
        if not collected.values and not problems:
            problems.append(skillkit.Problem("targets", "目标表", "missing", "目标表没有可计算的蛋白项目。"))
    return collected.values, problems


def parse_age(raw, manifest):
    if raw is None:
        return None, []
    try:
        age = skillkit.parse_number(raw)
    except ValueError:
        return None, [skillkit.Problem("age", "实足年龄", "parse", "实足年龄必须是有限数值。")]
    return age, skillkit.check_scalar(manifest, "age", age)


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--sex")
    parser.add_argument("--age")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    # A failed rerun must never leave the preceding person's numerical output.
    for name in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = collect(args.measurements, manifest)
    age, age_problems = parse_age(args.age, manifest)
    problems.extend(age_problems)
    sex = {"male": "male", "female": "female", "男": "male", "女": "female"}.get((args.sex or "").strip().lower())
    if sex is None:
        problems.append(skillkit.Problem("sex", "模型使用的性别", "missing" if args.sex is None else "category", "需要模型使用的性别：male/男或female/女；未知时不推测。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, targets=True)
        problems.extend(target_problems)
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text().split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    score = compute(values, sex)
    skillkit.write_result(args.out, manifest, {"mitoage_score": score})
    scenarios = levers(values, sex, targets, manifest)
    (args.out / "levers.json").write_text(json.dumps(scenarios, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 本次结果", "",
             f"MitoAge 线性评分：**{score:.6f}**（仍在验证）。", "",
             "输入为25项质控后自然对数蛋白丰度及性别。实足年龄不参与公式。",
             "这不是年龄（岁）或健康分档。论文没有给出可用于个人的正常范围、百分位或疾病风险阈值。",
             "暂按论文所述自然对数丰度与公开权重计算；尚无完整个人案例核对其最终尺度，不能把这个数当作已校准的绝对耗氧量。"]
    if age is None:
        lines.append("未提供实足年龄，无法核对是否处于研究实际年龄范围。")
    elif not OBSERVED_AGES[0] <= age <= OBSERVED_AGES[1]:
        lines.append("你的年龄超出研究实际年龄范围（22–92岁），结果的适用性未得到验证。")
    if score < 0:
        lines.append("本次线性评分为负；它不表示负的细胞耗氧量，也不据此判定线粒体功能异常。")
    if targets:
        lines += ["", "## 目标值的模型比较", "",
                  f"全部目标同时代入：{scenarios['targets']['mitoage_score']:.6f}；评分变化：{scenarios['targets']['mitoage_score_delta']:+.6f}。",
                  scenarios["note_zh"], "", "| 项目 | 当前自然对数值 | 目标自然对数值 | 单项评分变化 |", "|---|---:|---:|---:|"]
        for item in scenarios["levers"]:
            lines.append(f"| {item['label_zh']} | {item['from']:.6g} | {item['to']:.6g} | {item['mitoage_score_delta']:+.6f} |")
    lines += ["", "## 输入与逐项贡献", "",
              "单位1表示自然对数后的无量纲数值；不同蛋白的系数不是临床重要性排序。",
              "", "| 蛋白 | ln(RFU) | 线性项 |", "|---|---:|---:|"]
    specs = {s["key"]: s for s in skillkit.input_specs(manifest)}
    for key, weight in WEIGHTS.items():
        lines.append(f"| {specs[key]['label_zh']} | {values[key]:.6g} | {weight * values[key]:.6f} |")
    lines += [f"| 截距 | — | {INTERCEPT:.6f} |",
              f"| 性别项 | {'男' if sex == 'male' else '女'} | {MALE_WEIGHT if sex == 'male' else 0:.6f} |",
              "", f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
