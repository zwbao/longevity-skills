"""Same-condition VL ultrasound thickness contrasts; standard library only."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, GS_MEN_INTERACTION, GS_WOMEN, GS_WOMEN_CI,
                     STS_IRR, STS_IRR_CI, THICKNESS_KEYS, TITLE)


def contrast(delta_mm, sex):
    if sex not in {"female", "male"}:
        raise ValueError("sex must be female or male")
    slope = GS_WOMEN + (GS_MEN_INTERACTION if sex == "male" else 0)
    gait_ci = sorted(b * delta_mm for b in GS_WOMEN_CI) if sex == "female" else (None, None)
    sts_ci = sorted(b ** delta_mm for b in STS_IRR_CI)
    return {"thickness_difference_mm": delta_mm,
            "gait_speed_difference_m_s": slope * delta_mm,
            "gait_speed_ci_low_m_s": gait_ci[0], "gait_speed_ci_high_m_s": gait_ci[1],
            "sts_count_ratio": STS_IRR ** delta_mm,
            "sts_ratio_ci_low": sts_ci[0], "sts_ratio_ci_high": sts_ci[1]}


def evaluate(values, sex):
    return contrast(values[THICKNESS_KEYS[0]] - values[THICKNESS_KEYS[1]], sex)


def make_levers(values, targets, sex, manifest):
    current = evaluate(values, sex)
    specs = {s["key"]: s for s in manifest["inputs"]}
    slope = GS_WOMEN + (GS_MEN_INTERACTION if sex == "male" else 0)
    sensitivity = []
    for key, sign in zip(THICKNESS_KEYS, (1, -1)):
        sensitivity.append({"key": key, "label_zh": specs[key]["label_zh"], "unit": "mm",
                            "value": values[key], "scenario_input": key == THICKNESS_KEYS[0],
                            "gait_speed_difference_m_s_per_mm": sign * slope,
                            "sts_count_ratio_per_mm": sign * current["sts_count_ratio"] * math.log(STS_IRR)})
    out = {"schema": "longevity-levers/1", "model": manifest["name"], "model_zh": TITLE,
           "current": current, "sensitivity": sensitivity, "levers": [], "note_zh": BOUNDARY}
    if targets:
        outputs = evaluate(dict(values, **targets), sex)
        for key, target in targets.items():
            moved = evaluate(dict(values, **{key: target}), sex)
            out["levers"].append({"key": key, "label_zh": specs[key]["label_zh"], "unit": "mm",
                                  "from": values[key], "to": target, "outputs": moved,
                                  "change": {k: moved[k] - current[k] for k in
                                             ("gait_speed_difference_m_s", "sts_count_ratio")}})
        out["targets"] = {"values": targets, "outputs": outputs}
    return out


def problem(key, kind, text):
    return skillkit.Problem(key, key, kind, text)


def collect(path, manifest, target=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem("targets" if target else "measurements", "file", f"无法读取输入表：{exc}")]
    problems = [p for p in collected.problems if not (target and p.kind == "missing")]
    if collected.unmatched:
        problems.append(problem("targets" if target else "measurements", "unknown",
                                "有未识别的项目：" + "、".join(collected.unmatched)))
    if target:
        if THICKNESS_KEYS[1] in collected.values:
            problems.append(problem(THICKNESS_KEYS[1], "target", "参照厚度固定；目标文件只接受个人股外侧肌厚度。"))
        if not collected.values and not problems:
            problems.append(problem("targets", "missing", "目标表为空，请填写要比较的股外侧肌厚度。"))
    return collected.values, problems


def scalar(manifest, key, raw):
    if raw is None:
        return None, skillkit.check_scalar(manifest, key, None)
    try:
        value = skillkit.parse_number(raw)
    except ValueError:
        return None, [problem(key, "parse", f"{key} 需要有限数值。")]
    return value, skillkit.check_scalar(manifest, key, value)


def result_lines(outputs):
    low, high = outputs["gait_speed_ci_low_m_s"], outputs["gait_speed_ci_high_m_s"]
    gait_interval = "无法计算：未公布主效应与交互项的协方差" if low is None else f"{low:.4f} 至 {high:.4f}"
    return ["", "| 指标 | 模型对比值 | 斜率传播的 95% 区间 |",
            "| --- | ---: | --- |",
            f"| 步速差（个人减参照，m/s） | {outputs['gait_speed_difference_m_s']:+.4f} | {gait_interval} |",
            f"| 30 秒起立期望次数比（个人/参照） | {outputs['sts_count_ratio']:.4f} | "
            f"{outputs['sts_ratio_ci_low']:.4f} 至 {outputs['sts_ratio_ci_high']:.4f} |"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--eligible", help="1=已核对符合研究人群和测量条件，0=不符合或不确定；见 SKILL.md")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "levers.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    _, age_problems = scalar(manifest, "age", args.age)
    problems += age_problems
    eligible, eligibility_problems = scalar(manifest, "eligible", args.eligible)
    problems += eligibility_problems
    if not eligibility_problems and eligible != 1:
        problems.append(problem("eligible", "population", "仅在已核对符合研究人群与超声测量条件时计算（--eligible 1）；不符合或不确定时不计算。"))
    sex = {"female": "female", "女": "female", "male": "male", "男": "male"}.get((args.sex or "").strip().lower())
    if sex is None:
        problems.append(problem("sex", "missing" if args.sex is None else "value", "需提供论文模型使用的性别：female/女 或 male/男。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, target=True)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = evaluate(values, sex)
    levers = make_levers(values, targets, sex, manifest)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 同条件比较", "",
             f"入院股外侧肌厚度：{values[THICKNESS_KEYS[0]]:g} mm；你指定的参照：{values[THICKNESS_KEYS[1]]:g} mm。",
             f"厚度差（个人减参照）：{outputs['thickness_difference_mm']:+g} mm。参照不是健康阈值。",
             "比较固定年龄、BMI、性别、试验组别及评估时点，仅改变入院时的股外侧肌厚度。",
             "步速差为正表示模型中较快；次数比大于 1 表示模型中期望次数较多，不能由次数比推出实际完成次数。"]
    lines += result_lines(outputs)
    lines += ["", "区间只传播已发表斜率的不确定性，不是个人预测区间，也不包含测量误差和外推误差。",
              "肌厚的实测最小值和最大值未公布；输入范围只用于排查录入错误，不能证明处于研究支持范围内。",
              "研究只测了入院肌厚；未发现肌厚与恢复轨迹存在明确关联。不能把两次实测肌厚的变化解释为个人恢复获益。"]
    if sex == "male":
        lines += ["男性步速关联未达到统计学显著；此处保留模型估计值，不把它解释为确定改善。男性区间需要协方差，不能把两项区间端点相加。"]
    lines += ["起立次数关联估计不精确，置信区间下限四舍五入后为 1.00。",
              "水肿、脱水和液体变化可能影响厚度；其他肌肉、其他扫描位置及住院后复测不能直接代入。"]
    if targets:
        lines += ["", "## 目标情景", "",
                  f"你给出的厚度情景为 {targets[THICKNESS_KEYS[0]]:g} mm，参照值保持固定。",
                  "这里只回答模型在另一入院厚度下如何变化，不设定康复目标，也不估计训练后的因果效果。"]
        lines += result_lines(levers["targets"]["outputs"])
    lines += ["", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / "levers.json").write_text(json.dumps(levers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
