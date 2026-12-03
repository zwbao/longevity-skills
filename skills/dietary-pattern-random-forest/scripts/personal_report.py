"""Personal questionnaire classification and discrete user-supplied scenarios."""
import argparse
import csv
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, FEATURES, LABELS, PATTERNS, TITLE, pattern_label, question


def collect(path, manifest, partial=False):
    if partial:
        manifest = {**manifest, "inputs": [{**s, "required": False} for s in manifest["inputs"]]}
    try:
        got = skillkit.collect_file(path, manifest)
    except (OSError, UnicodeError, csv.Error, ValueError, AttributeError, TypeError) as exc:
        return {}, [skillkit.Problem("measurements", "问卷表", "file", f"无法读取问卷表：{exc}")]
    problems = list(got.problems)
    for key, value in got.values.items():
        if value not in (0, 1):
            problems.append(skillkit.Problem(key, LABELS[key], "category", "回答只能填 1（是）或 0（否），不能填小数。"))
    for name in got.unmatched:
        problems.append(skillkit.Problem(name, name, "unknown", f"不认识项目「{name}」，请使用问卷列出的十二项名称。"))
    if partial and not got.values and not problems:
        problems.append(skillkit.Problem("targets", "目标表", "missing", "目标表至少需要一项回答。"))
    return got.values, problems


def levers(model, values, targets):
    current = model.predict(values)

    def scenario(key, value):
        outputs = model.predict({**values, key: value})
        return {"key": key, "label_zh": LABELS[key], "unit": "1",
                "from": values[key], "to": value, "outputs": outputs,
                "vote_fraction_delta": {f"dp{i}": outputs[f"dp{i}_vote_fraction"] - current[f"dp{i}_vote_fraction"] for i in (1, 2, 3)},
                "class_changed": outputs["dietary_pattern"] != current["dietary_pattern"]}

    output = {"schema": "longevity-levers/1", "model": "dietary_pattern_rf",
              "model_zh": TITLE, "current": current,
              "sensitivity": [scenario(k, 1-values[k]) for k in FEATURES],
              "levers": [scenario(k, v) for k, v in targets.items()],
              "note_zh": "敏感度是单项是/否回答翻转时的离散分类和投票变化；目标由用户提供。类别没有健康分值或排序，投票不是疾病概率，变化不是饮食建议或因果获益。"}
    if targets:
        output["targets"] = {"values": targets, "outputs": model.predict({**values, **targets})}
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "levers.json", "report.md", "model_error.json"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = collect(args.measurements, manifest)
    targets = {}
    if args.targets is not None:
        targets, target_errors = collect(args.targets, manifest, partial=True)
        problems += [skillkit.Problem(p.key, p.label, p.kind, "目标表：" + p.message_zh) for p in target_errors]
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, "age", age)
        except ValueError:
            problems.append(skillkit.Problem("age", "年龄", "parse", "年龄须为有限数值，以岁计。"))
    if args.sex is not None and args.sex not in ("male", "female"):
        problems.append(skillkit.Problem("sex", "性别", "category", "性别参数接受 male 或 female；仅作背景，可省略。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = report.read_text().split("\n", 1)[1]
        report.write_text("\n".join(card) + body)
        return skillkit.EXIT_INPUT_PROBLEM

    try:
        from forest import load_model
        model = load_model()
        outputs = model.predict(values)
        changes = levers(model, values, targets)
    except (OSError, ValueError, ImportError) as exc:
        message = f"模型或运行依赖未就绪，本次没有分类：{exc}"
        (args.out / "report.md").write_text("\n".join(card + [message, "", f"边界：{BOUNDARY}"]) + "\n")
        (args.out / "model_error.json").write_text(json.dumps({"error": message}, ensure_ascii=False) + "\n")
        return 2

    lines = card + ["## 你的结果", "", f"问卷对应的模式：**{pattern_label(outputs['dietary_pattern'])}**。",
                    "这是对食物选择组合的分类，不是饮食质量总分。", "",
                    "| 饮食模式 | 模型投票占比 |", "| --- | ---: |"]
    for i, label in enumerate(PATTERNS.values(), 1):
        lines.append(f"| {label} | {outputs[f'dp{i}_vote_fraction']:.1%} |")
    lines += ["", "投票占比只反映模型内部的分类支持程度，不是患病概率，也不是个体分类准确率。最高票并列时列出全部并列模式，不随机选一类。",
              "", "## 本次问卷", "", "| 食物 | 问题 | 回答 |", "| --- | --- | --- |"]
    lines += [f"| {LABELS[k]} | {question(k)} | {'是' if values[k] else '否'} |" for k in FEATURES]
    lines += ["", "原问卷反映日常饮食习惯，没有规定回顾天数；“经常”没有具体次数标准，不能自行换成每日克数。",
              "原研究为中国体检中心招募、无已知重大疾病的成年人，整体较年轻。问卷未经过独立验证，分类器仅做了内部验证，对老年人、已知心血管病患者或其他地区人群的适用性尚不明确。",
              "中国适应型地中海式饮食只是研究中一个聚类的名称，不等同于传统地中海饮食依从性评分。",
              "验证状态：仍在验证。作者公布了完整模型，但全文、补充材料和示例仓库没有个人输入对应的刊载分类结果；不能称为复现了论文个人算例。"]
    if age is not None and age <= 18:
        lines.append("你的年龄不在论文纳入的成年人（大于18岁）范围内；计算仅是模型对回答的映射。")
    if targets:
        lines += ["", "## 你提供的目标情景", "",
                  f"所有目标回答同时成立时：{pattern_label(changes['targets']['outputs']['dietary_pattern'])}。",
                  "单独改变一项时："]
        lines += [f"- {row['label_zh']}：{'是' if row['from'] else '否'} → {'是' if row['to'] else '否'}；{pattern_label(row['outputs']['dietary_pattern'])}。" for row in changes["levers"]]
        lines.append("分类变化不代表动脉硬度会随之变化，也不为目标的健康价值排序。")
    lines += ["", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / "levers.json").write_text(json.dumps(changes, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
