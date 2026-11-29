"""Single-predictor conditional-quantile contrasts; no full gait prediction."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, PREDICTORS

TITLE = "BMI与握力的步速分位数关联对比"


def contrast(predictor, quantile, value, reference):
    beta, low, high = PREDICTORS[predictor]["coefficients"][quantile]
    delta = value - reference
    bounds = sorted((low * delta, high * delta))
    return {
        "predictor": predictor,
        "quantile_pct": quantile,
        "association_difference_m_s": beta * delta,
        "coefficient_ci_low_m_s": bounds[0],
        "coefficient_ci_high_m_s": bounds[1],
    }


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def scalar(manifest, key, raw):
    try:
        value = skillkit.parse_number(raw) if raw is not None else None
    except (ValueError, TypeError):
        return None, [problem(key, "parse", f"{key} 需要有限数值。")]
    return value, skillkit.check_scalar(manifest, key, value)


def collect(path, manifest, spec, target=False):
    label = "目标表" if target else "测量表"
    try:
        found = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return {}, [problem("targets" if target else "measurements", "file", f"无法读取{label}：{exc}")]
    problems = list(found.problems)
    if found.unmatched:
        problems.append(problem("measurements", "unknown", f"{label}含未识别项目：" + "、".join(found.unmatched)))
    if spec:
        key = spec["key"]
        if key not in found.values and not any(p.key == key for p in problems):
            problems.append(problem(key, "missing", f"{label}缺少{spec['label_zh']}，请提供 {spec['unit']} 数值。"))
        other = set(found.values) - {key}
        if other:
            problems.append(problem("measurements", "scope", f"每次只对比一个指标；{label}请仅保留 {key}。"))
    return found.values, problems


def make_levers(manifest, predictor, quantile, value, target):
    spec = PREDICTORS[predictor]
    reference = spec["reference"]
    current = contrast(predictor, quantile, value, reference)
    beta = spec["coefficients"][quantile][0]
    payload = {
        "schema": "longevity-levers/1", "model": manifest["name"], "model_zh": TITLE,
        "current": current, "reference": {"value": reference, "unit": spec["unit"], "source": "Table 3 Q25"},
        "sensitivity": [{"key": spec["key"], "label_zh": spec["label_zh"], "unit": spec["unit"],
                         "value": value, "gait_m_s_per_unit": beta, "modifiable": True}],
        "levers": [], "note_zh": BOUNDARY,
    }
    if target is not None:
        outputs = contrast(predictor, quantile, target, reference)
        target_vs_current = contrast(predictor, quantile, target, value)
        payload["targets"] = {"values": {spec["key"]: target}, "outputs": outputs}
        payload["levers"].append({
            "key": spec["key"], "label_zh": spec["label_zh"], "unit": spec["unit"],
            "from": value, "to": target, "outputs": outputs,
            "change": {"association_difference_m_s": target_vs_current["association_difference_m_s"]},
            "contrast": target_vs_current,
            "note_zh": "目标由用户提供，仅换算同一条件分位数的关联差，不表示建议或实际收益。",
        })
    return payload


def append_contrast(lines, outputs):
    lines += [
        f"关联差值：{outputs['association_difference_m_s']:+.5f} m/s。",
        f"由系数95%置信区间传播的范围：[{outputs['coefficient_ci_low_m_s']:+.5f}, "
        f"{outputs['coefficient_ci_high_m_s']:+.5f}] m/s。",
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--predictor", default="bmi", help="bmi 或 grip；每次仅对比一个指标")
    parser.add_argument("--quantile", default="16", help="BMI：16、50、78；平均握力：16")
    parser.add_argument("--age")
    parser.add_argument("--sex", help="可选；male/female/男/女，仅作背景")
    parser.add_argument("--independent", help="1=社区居住且ADL/IADL均独立；0=不符合")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    spec = PREDICTORS.get(args.predictor)
    problems = []
    if not spec:
        problems.append(problem("predictor", "choice", "predictor 只接受 bmi 或 grip。"))
    age, issues = scalar(manifest, "age", args.age)
    problems += issues
    independent, issues = scalar(manifest, "independent", args.independent)
    problems += issues
    if not issues and independent != 1:
        problems.append(problem("independent", "population", "仅适用于社区居住且ADL/IADL均独立者；请确认后填写1。"))
    quantile, issues = scalar(manifest, "quantile", args.quantile)
    problems += issues
    if not issues and (quantile not in (16, 50, 78) or (spec and quantile not in spec["coefficients"])):
        problems.append(problem("quantile", "unsupported", "BMI支持16、50、78分位；握力仅支持16分位，其他握力分位不能按线性系数换算。"))
    if args.sex is not None and args.sex.strip().lower() not in {"male", "female", "男", "女"}:
        problems.append(problem("sex", "choice", "性别仅接受male/female/男/女，可不填；不进入本对比公式。"))
    values, issues = collect(args.measurements, manifest, spec)
    problems += issues
    targets = {}
    if args.targets is not None:
        targets, issues = collect(args.targets, manifest, spec, target=True)
        problems += issues
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    quantile = int(quantile)
    value = values[spec["key"]]
    target = targets.get(spec["key"])
    reference = spec["reference"]
    outputs = contrast(args.predictor, quantile, value, reference)
    levers = make_levers(manifest, args.predictor, quantile, value, target)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的关联对比", "",
             f"年龄：{age:g}岁；已确认社区居住且日常及工具性日常活动独立。",
             f"所选指标：{spec['label_zh']}；当前值 {value:g} {spec['unit']}。",
             f"固定参照：{reference:g} {spec['unit']}（论文表 3 第25百分位，仅作对比参照，不是健康目标）。",
             f"模型：三年后步速的第{quantile}条件分位数；不是你的个人百分位。",
             "假设年龄、性别、基线步速及模型中其他变量完全相同，仅比较所选指标。", ""]
    append_contrast(lines, outputs)
    lines += ["", "负值表示相对参照的该条件分位数步速更低，正值表示更高。",
              "区间只传播所选系数的不确定性，不是个人预测区间；不包含测量误差或外推误差。",
              "本次始终使用表 2 的原单位线性系数。表 3 的BMI第50、78分位系数与表 2 不一致；"
              "仅第16分位的BMI及握力四分位距例子在舍入容差内复现，不代表完整模型已经复现。",
              "输入范围仅用于发现单位或录入错误，不代表研究已验证整个范围；本研究尚无独立外部人群验证。"]
    if args.predictor == "grip":
        lines += ["握力需要平均握力，不能用最大握力代替；第78分位涉及交互项，未在此计算。"]
    if target is not None:
        lines += ["", "## 用户目标情景", "",
                  f"用户目标：{target:g} {spec['unit']}；目标由用户提供，不表示建议采用。",
                  "目标相对当前值的关联差（其余条件保持不变）："]
        append_contrast(lines, levers["levers"][0]["contrast"])
        lines += ["目标相对同一固定参照的关联差："]
        append_contrast(lines, levers["targets"]["outputs"])
    lines += ["", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / "levers.json").write_text(json.dumps(levers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
