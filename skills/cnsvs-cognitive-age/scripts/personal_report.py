"""Offline CNS Vital Signs standard-score to cognitive-age conversion."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import AGE_BOUNDS, BOUNDARY, DOMAINS, REFERENCE_SCORE

TITLE = "CNS Vital Signs 认知等效年龄"


def unbounded_gap(domain, score):
    return DOMAINS[domain]["years_per_point"] * (REFERENCE_SCORE - score)


def calculate(domain, score, age):
    gap = unbounded_gap(domain, score)
    unbounded_age = age + gap
    bounded_age = min(AGE_BOUNDS[1], max(AGE_BOUNDS[0], unbounded_age))
    bound = "lower" if unbounded_age < AGE_BOUNDS[0] else "upper" if unbounded_age > AGE_BOUNDS[1] else "none"
    return {"age_years": bounded_age, "gap_years": bounded_age - age,
            "unbounded_gap_years": gap, "bound": bound}


def collect(path, manifest):
    try:
        result = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, csv.Error, AttributeError, TypeError) as exc:
        return skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "测验分数表", "file", f"无法读取分数表，请提供 marker,value,unit 格式 CSV：{exc}")])
    for name in result.unmatched:
        result.problems.append(skillkit.Problem(name, name, "unknown",
            "不支持此指标；请使用 CNS Vital Signs 领域标准分及对应有效性。全局认知、原始分和其他测验不能换算。"))
    return result


def model_outputs(scores, age):
    return {domain + "_" + key: value
            for domain, score in scores.items()
            for key, value in calculate(domain, score, age).items()}


def levers_payload(scores, targets, age):
    current = model_outputs(scores, age)
    sensitivity = []
    levers = []
    for d, score in scores.items():
        k = DOMAINS[d]["years_per_point"]
        raw_age = age + unbounded_gap(d, score)
        at_kink = raw_age in AGE_BOUNDS
        slope = -k if AGE_BOUNDS[0] < raw_age < AGE_BOUNDS[1] else 0.0
        sensitivity.append({"key": d + "_score", "value": score, "unit": "score",
                            "unbounded_years_per_point": -k,
                            "bounded_years_per_point": None if at_kink else slope,
                            "note_zh": "限幅拐点处导数不唯一。" if at_kink else "仅表示分数换算的数学变化，不表示治疗效果。"})
        if d in targets:
            before, after = calculate(d, score, age), calculate(d, targets[d], age)
            levers.append({"key": d + "_score", "from": score, "to": targets[d], "unit": "score",
                           "age_years": after["age_years"], "gap_years": after["gap_years"],
                           "gap_delta_years": after["gap_years"] - before["gap_years"],
                           "outputs": model_outputs({**scores, d: targets[d]}, age)})
    return {"schema": "longevity-levers/1", "skill": "cnsvs-cognitive-age",
            "current": current, "targets": model_outputs({**scores, **targets}, age) if targets else None,
            "sensitivity": sensitivity, "levers": levers,
            "note_zh": "假设同一测验的有效标准分改变、实足年龄不变；不是可达到的目标承诺或脑损伤恢复预测。各领域分别换算，不合并总年龄。"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="实足年龄，岁")
    parser.add_argument("--sex", help="研究适用人群：female 或女")
    parser.add_argument("--targets", type=Path, help="可选同领域标准分情景 CSV")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "report.md", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    collected = collect(args.measurements, manifest)
    problems = list(collected.problems)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    except (ValueError, TypeError):
        problems.append(skillkit.Problem("age", "实足年龄", "parse", "年龄须为有限数值，单位为岁。"))
    if args.sex is None or args.sex.casefold() not in {"female", "女"}:
        problems.append(skillkit.Problem("sex", "性别", "population",
            "本研究仅包括女性；需确认性别为 female 或女，其他人群不在本实现适用范围内。"))
    scores = {}
    for d, spec in DOMAINS.items():
        score = collected.values.get(d + "_score")
        valid = collected.values.get(d + "_valid")
        if score is None and valid is None:
            continue
        if score is None:
            problems.append(skillkit.Problem(d + "_score", spec["label_zh"], "missing", "提供了有效性，但缺少该领域的年龄校正标准分。"))
        if valid is None:
            problems.append(skillkit.Problem(d + "_valid", spec["label_zh"], "missing", "需从原始报告核对本领域有效性并填 valid=1；不能猜填。"))
        elif valid != 1:
            problems.append(skillkit.Problem(d + "_valid", spec["label_zh"], "validity",
                "有效性须为 1 才能换算；0 表示无效，不接受小数。无效标记不证明缺乏努力，可能与严重困难有关，应由测评人员解释。"))
        if score is not None:
            scores[d] = score
    if not scores:
        problems.append(skillkit.Problem("measurements", "测验标准分", "missing", "至少需要一个领域的 CNS Vital Signs 年龄校正标准分及其有效性。"))
    targets = {}
    if args.targets is not None:
        target_manifest = {**manifest, "inputs": [x for x in manifest["inputs"] if x["key"].endswith("_score")]}
        target_data = collect(args.targets, target_manifest)
        problems.extend(target_data.problems)
        for key, value in target_data.values.items():
            d = key.removesuffix("_score")
            if d not in scores:
                problems.append(skillkit.Problem(key, DOMAINS[d]["label_zh"], "missing", "情景领域缺少当前有效标准分，不能比较。"))
            else:
                targets[d] = value
        if not target_data.values:
            problems.append(skillkit.Problem("targets", "情景分数", "missing", "情景文件中至少需要一个当前已测领域的标准分。"))
    heading = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 2)[2]
        path.write_text("\n".join(heading) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = model_outputs(scores, age)
    skillkit.write_result(args.out, manifest, outputs)
    payload = levers_payload(scores, targets, age)
    (args.out / "levers.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = heading + ["## 你的结果", "", f"实足年龄：{age:g} 岁。以下仅列出已提供且确认有效的领域。", "",
        "| 认知领域 | 年龄校正标准分 | 认知等效年龄（岁） | 与实足年龄之差（年） | 限幅 |",
        "| --- | ---: | ---: | ---: | --- |"]
    bound_labels = {"none": "未触及", "lower": "触及18岁下限", "upper": "触及90岁上限"}
    for d, score in scores.items():
        v = calculate(d, score, age)
        lines.append(f"| {DOMAINS[d]['label_zh']} | {score:g} | {v['age_years']:.1f} | {v['gap_years']:+.1f} | {bound_labels[v['bound']]} |")
    lines += ["", "正差表示测验表现等效于较年长者，负差表示等效于较年轻者；不是损失或恢复的寿命。",
        "所有年龄均限制在18–90岁。触及边界表示表现超出此换算范围，不能把边界数值当成精确年龄；机器结果保留限幅前差值用于核查。",
        "简单注意、社会敏锐度等领域的年龄斜率较平，换算出的年数尤其不稳定；论文认为精神运动速度、处理速度的换算较易解释。",
        "全局认知（Neurocognition Index）没有可用换算系数；不补齐缺失领域、不平均各领域得到一个总脑年龄。",
        "研究是经历伴侣身体暴力的女性横断面样本，没有受伤前基线或独立个人预测验证；不能把年龄差归因于某次损伤。",
        "本实现使用公开的四舍五入系数，不给个人置信区间或诊断分档。", ""]
    if targets:
        lines += ["## 分数变化情景", "", "只假设同一测验的有效标准分改变且实足年龄不变，不代表干预能达到该结果。", "",
                  "| 领域 | 情景标准分 | 情景等效年龄（岁） | 年龄差变化（年） |", "| --- | ---: | ---: | ---: |"]
        for lever in payload["levers"]:
            d = lever["key"].removesuffix("_score")
            lines.append(f"| {DOMAINS[d]['label_zh']} | {lever['to']:g} | {lever['age_years']:.1f} | {lever['gap_delta_years']:+.1f} |")
        lines.append("")
    lines += [f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
