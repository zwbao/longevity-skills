"""Offline application of the S20–S21 threshold rule to an existing PRS."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, MODELS, TITLE


def lookup(ancestry, model_id):
    model = MODELS.get(model_id)
    if model is None or model["ancestry"] != ancestry:
        raise ValueError("遗传祖源与补表 S21 的模型不匹配。")
    return model


def classify(score, ancestry, model_id):
    model = lookup(ancestry, model_id)
    return {
        "prs_z_score": score,
        "threshold_score": model["threshold"],
        "prs_group": "at_or_above_threshold" if score >= model["threshold"] else "below_threshold",
        "genetic_ancestry": ancestry,
        "model_id": model_id,
    }


def problem(key, message, kind="invalid"):
    return skillkit.Problem(key, key, kind, message)


def collect_provenance(path):
    if path is None:
        return {}, [problem("provenance", "缺少 PRS 计算来源文件；需由原计算方说明遗传祖源、模型和是否与论文采用同一处理及参考标准化。", "missing")]
    try:
        meta = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, UnicodeError) as exc:
        return {}, [problem("provenance", f"无法读取 PRS 来源 JSON：{exc}")]
    if not isinstance(meta, dict):
        return {}, [problem("provenance", "PRS 来源 JSON 必须是一个对象。")]
    issues = []
    required = ("ancestry", "model_id", "gwas", "algorithm", "hyperparameters",
                "score_scale", "matches_paper_processing", "source_note")
    for key in required:
        if key not in meta:
            issues.append(problem(key, f"PRS 来源文件缺少 {key}；请向原计算方核实，不能按祖源自动补齐。", "missing"))
    if issues:
        return meta, issues
    if not isinstance(meta["model_id"], str) or meta["model_id"] not in MODELS:
        issues.append(problem("model_id", "仅接受 S21 对应的 prs11、prs12、prs13、prs14；不能替换其他 PRS。"))
    else:
        model = MODELS[meta["model_id"]]
        for key in ("ancestry", "gwas", "algorithm", "hyperparameters"):
            # Canonical JSON also distinguishes booleans from numerical parameters.
            actual = json.dumps(meta[key], sort_keys=True, ensure_ascii=False)
            expected = json.dumps(model[key], sort_keys=True, ensure_ascii=False)
            if actual != expected:
                issues.append(problem(key, f"来源文件的 {key} 与所选模型的 S21 定义不一致；不能直接套用切点。"))
    if meta["score_scale"] != "paper_reference_standardized":
        issues.append(problem("score_scale", "需要与论文完全相同的参考标准化分数；原始 PRS、百分位、队列内 z 分数或当前 GenoPred 默认输出不能直接代入。"))
    if meta["matches_paper_processing"] is not True:
        issues.append(problem("matches_paper_processing", "尚未确认评分权重、预处理和参考标准化与原研究一致；请由原计算方核实。"))
    if not isinstance(meta["source_note"], str) or not meta["source_note"].strip():
        issues.append(problem("source_note", "请填写原计算报告或处理记录的出处，说明同方法同标度的核实依据。", "missing"))
    return meta, issues


def fail(out, manifest, issues):
    path = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    first, rest = path.read_text(encoding="utf-8").split("\n", 1)
    path.write_text(first + "\n\n" + "\n".join(paper_card_lines()) + "\n" + rest, encoding="utf-8")
    skillkit.write_result(out, manifest, {x["key"]: None for x in manifest["outputs"]})
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--provenance", type=Path)
    parser.add_argument("--age", help="测量时实足年龄（岁）；研究人群至少 65 岁")
    parser.add_argument("--sex", help="可选背景，不改变阈值：male/female/other/unknown/男/女")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "result.json", "problems.json", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    issues = []
    values = {}
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values = collected.values
        issues.extend(collected.problems)
        # skillkit permits a canonical key to imply its unit. Here even a
        # canonical key must carry the explicit score unit, because a PRS
        # label alone is insufficient to distinguish scales.
        for key, source in collected.sources.items():
            if not skillkit.normalize_unit(source["unit"]):
                issues.append(problem(key, "标准化 PRS 必须明确填写单位 score，并另附计算来源说明。", "unit_missing"))
        for name in collected.unmatched:
            issues.append(problem("measurements", f"未识别测量项目「{name}」；仅接受同标度的标准化 PRS。"))
    except (OSError, ValueError, UnicodeError, csv.Error, AttributeError, TypeError) as exc:
        issues.append(problem("measurements", f"无法读取测量表：{exc}"))
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        issues.extend(skillkit.check_scalar(manifest, "age", age))
    except (TypeError, ValueError):
        issues.append(problem("age", "年龄必须是有限数值，单位为岁。"))
    if args.sex is not None and args.sex not in ("male", "female", "other", "unknown", "男", "女"):
        issues.append(problem("sex", "性别背景接受 male/female/other/unknown/男/女；不改变计算。"))
    meta, source_issues = collect_provenance(args.provenance)
    issues.extend(source_issues)
    if issues:
        return fail(args.out, manifest, issues)
    result = classify(values["prs_z_score"], meta["ancestry"], meta["model_id"])
    model = MODELS[meta["model_id"]]
    skillkit.write_result(args.out, manifest, result)
    group_zh = "达到或超过研究阈值" if result["prs_group"] == "at_or_above_threshold" else "低于研究阈值"
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
             f"来源文件记载的遗传祖源：{model['ancestry_zh']}（{model['ancestry']}）；年龄：{age:g} 岁。",
             f"标准化 PRS：{values['prs_z_score']:.12g}；对应研究阈值：{model['threshold']:.3f}。",
             f"阈值对照：**{group_zh}**。相等归入达到阈值组；判断使用输入的完整精度，不先四舍五入。",
             f"模型：{meta['model_id']}；{model['gwas']}；{model['algorithm']}。",
             "这里采用补表 S20–S21 的分组规则。阈值来源于同一病例对照样本内的优化，并非经独立人群验证的临床界值。",
             "达到阈值不表示已经患病，低于阈值也不排除疾病；病例组还纳入了轻度认知障碍。",
             "本次对照以所提供来源记录的同方法、同标度声明为前提，程序没有重跑基因评分，也无法独立验证该声明。",
             "原始分数、百分位或换了参考人群的 z 分数不能与本切点混用。遗传祖源不能由国籍、民族或自报种族替代。",
             "论文切点仅公布至小数点后三位；接近切点时应保留输入精度及这一舍入限制。",
             "PRS 是遗传评分，不能把分数下降当作生活方式目标。",
             "", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
