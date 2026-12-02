"""Calculate complete-panel raw TAGS from already normalized personal RNA data."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, CLOCKS, NORMALIZATION, load_weights, output_key


def score(values, weights):
    # Eq. (1). Direct indexing deliberately disallows missing-gene imputation.
    return math.fsum(values[key] * beta for key, beta in weights.items()) / len(weights)


def calculate(values, models):
    return {output_key(clock): score(values, weights) for clock, weights in models.items()}


def collect(path, manifest, targets=False):
    try:
        collected = skillkit.collect_file(Path(path) if path else None, manifest)
    except (OSError, UnicodeError, ValueError) as exc:
        collected = skillkit.Collected()
        collected.problems.append(skillkit.Problem("measurements", "表达文件", "file", f"无法读取表达文件：{exc}"))
    if targets:
        for name in collected.unmatched:
            collected.problems.append(skillkit.Problem(name, name, "unknown", "目标基因不属于所选模型或名称无法识别。"))
        if not collected.values and not collected.problems:
            collected.problems.append(skillkit.Problem("targets", "目标表达", "missing", "目标文件没有可用的表达值。"))
    # Require units even for canonical keys, whose suffix otherwise allows omission.
    for key, source in collected.sources.items():
        if not source["unit"].strip():
            collected.problems.append(skillkit.Problem(key, key, "unit_missing", "无量纲 log2CPM 的单位栏必须写 1，并确认归一化流程。"))
    return collected


def levers(values, models, target_values, manifest):
    current = calculate(values, models)
    specs = {s["key"]: s for s in manifest["inputs"]}
    sensitivity = []
    for key, value in values.items():
        slopes = {output_key(c): w.get(key, 0.0) / len(w) for c, w in models.items()}
        sensitivity.append({"key": key, "label_zh": specs[key]["label_zh"], "unit": "1",
                            "value": value, "score_per_unit": slopes})
    moved = {**values, **target_values}
    target_scores = calculate(moved, models) if target_values else None
    individual = []
    for key, target in target_values.items():
        alone = calculate({**values, key: target}, models)
        individual.append({"key": key, "from": values[key], "to": target, "unit": "1",
                           "outputs": alone, "delta": {k: alone[k] - current[k] for k in current}})
    return {"schema": "longevity-levers/1", "skill": manifest["name"],
            "note_zh": "仅为固定其他输入时的代数情景；基因表达不是已验证的个人健康目标，变化不代表干预获益。",
            "current": current, "sensitivity": sensitivity, "targets": target_scores,
            "levers": individual}


def main(argv=None):
    parser = argparse.ArgumentParser(description="个人原始 TAGS；只接受预处理后的全血 RNA 表达。")
    parser.add_argument("--measurements")
    parser.add_argument("--normalization")
    parser.add_argument("--clock", default="all")
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--targets")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    # A failed rerun must not leave an earlier personal result available to callers.
    for name in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    problems = []
    if args.normalization != NORMALIZATION:
        problems.append(skillkit.Problem("normalization", "归一化流程", "scale",
                        "请提供全血 RNA 经 edgeR TMM、cpm(log=TRUE, prior.count=2) 处理后的 log2CPM，"
                        f"并使用 --normalization {NORMALIZATION} 确认；不能直接提交计数、CPM、TPM 或 FPKM。"))
    if args.clock not in (*CLOCKS, "all"):
        problems.append(skillkit.Problem("clock", "TAGS模型", "choice", "模型必须为 all 或 " + "、".join(CLOCKS)))
    all_models = load_weights()
    models = {c: w for c, w in all_models.items() if args.clock in (c, "all")}
    required = {key for weights in models.values() for key in weights}
    active = {**manifest, "inputs": [{**s, "required": True} for s in manifest["inputs"]
                                    if s["from"] == "measurements" and s["key"] in required]}
    collected = collect(args.measurements, active)
    problems.extend(collected.problems)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, "age", age))
        except ValueError:
            problems.append(skillkit.Problem("age", "实足年龄", "parse", "实足年龄需要有限数值，单位为岁。"))
    if args.sex not in (None, "男", "女", "male", "female", "其他", "other", "未知", "unknown"):
        problems.append(skillkit.Problem("sex", "性别", "choice", "性别可省略，或填写男、女、其他、未知（male/female/other/unknown）。"))
    target_values = {}
    if args.targets:
        target_manifest = {**active, "inputs": [{**s, "required": False} for s in active["inputs"]]}
        target_data = collect(args.targets, target_manifest, targets=True)
        problems.extend(target_data.problems)
        target_values = target_data.values
    card = "\n".join(paper_card_lines()) + "\n\n"
    if problems:
        path = skillkit.write_problems(args.out, problems, "没有计算 TAGS", BOUNDARY)
        path.write_text(card + path.read_text(encoding="utf-8"), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(collected.values, models)
    skillkit.write_result(args.out, manifest, result)
    payload = levers(collected.values, models, target_values, manifest)
    (args.out / "levers.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [card, "## 你的原始 TAGS", "", "验证状态：仍在验证，尚未复现论文印出的个人得分示例。", "",
             "输入为全血 RNA 已归一化的 log2CPM，单位栏 1 表示无量纲。以下分数未经年龄或细胞组成校正。", "",
             "| 模型 | 原始分数 | 完整基因数 |", "| --- | ---: | ---: |"]
    for clock, weights in models.items():
        lines.append(f"| {clock} | {result[output_key(clock)]:.10g} | {len(weights)} |")
    if age is not None:
        lines += ["", f"实足年龄：{age:g} 岁，仅作背景，不参与计算。"]
        if age < 55:
            lines.append("你的年龄低于论文推导样本的最低年龄，不能把该样本的关联直接用于你。")
    if args.sex:
        lines += ["", f"性别：{args.sex}，仅作背景，不参与计算。"]
    if collected.unmatched:
        lines += ["", f"表达文件中有 {len(collected.unmatched)} 行不属于所选模型或未识别，未参与计算；所选模型的必需基因已全部匹配。"]
    lines += ["", "各模型的量纲和数值尺度不同，不能直接比较分数大小；没有可用的个人正常范围或临床切点。"]
    if target_values:
        lines += ["", "## 假设表达值变化", "", payload["note_zh"], ""]
        for clock in models:
            key = output_key(clock)
            lines.append(f"- {clock}：所有目标同时代入时为 {payload['targets'][key]:.10g}，变化 {payload['targets'][key] - result[key]:+.10g}。")
    lines += ["", "边界：" + BOUNDARY, ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
