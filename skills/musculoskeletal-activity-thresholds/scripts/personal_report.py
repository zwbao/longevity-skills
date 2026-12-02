"""Compare a compatible activity summary with two independently printed cutoffs."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, DISEASES, INPUT_KEY, LABELS, MILLI_PER_UNIT,
                     TITLE, evaluate)


def collect(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [skillkit.Problem(INPUT_KEY, "整体活动加速度", "file", f"无法读取测量表：{exc}")]
    problems = list(collected.problems)
    # skillkit normally infers units from canonical keys. This ratio also
    # accepts percent, so explicitly require the unit even with that key.
    for key, source in collected.sources.items():
        if not skillkit.normalize_unit(source["unit"]):
            problems.append(skillkit.Problem(key, "整体活动加速度", "unit_missing",
                "请明确写1（重力比值）或%（该比值的百分数），不要省略单位。"))
    problems += [skillkit.Problem(key, key, "unmatched", "此表只接受整体活动加速度与重力加速度之比。")
                 for key in collected.unmatched]
    return collected.values, problems


def levers(ratio, target=None):
    current = evaluate(ratio)
    payload = {
        "schema": "longevity-levers/1", "model": "musculoskeletal_activity_thresholds",
        "model_zh": TITLE, "current": current,
        "sensitivity": [{"key": INPUT_KEY, "unit": "1", "value": ratio,
                         "difference_milligravity_per_unit_ratio": MILLI_PER_UNIT}],
        "levers": [],
        "note_zh": "敏感度只表示输入单位换算后的差值变化。分档为阶梯函数，不存在连续风险敏感度；用户指定目标只用于比较，不表示应达到该值。",
    }
    if target is not None:
        moved = evaluate(target)
        delta = (target - ratio) * MILLI_PER_UNIT
        payload["targets"] = {"values": {INPUT_KEY: target}, "outputs": moved,
                              "activity_delta_milligravity": delta}
        payload["levers"] = [{"key": INPUT_KEY, "unit": "1", "from": ratio, "to": target,
                               "outputs": moved, "activity_delta_milligravity": delta}]
    return payload


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--protocol", help="仅已核实研究测量可比性时填paper-comparable")
    parser.add_argument("--age", help="可选上下文，不参与计算")
    parser.add_argument("--sex", help="可选上下文，不参与计算")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "result.json", "problems.json", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = collect(args.measurements, manifest)
    if args.protocol != "paper-comparable":
        problems.append(skillkit.Problem("protocol", "测量可比性", "protocol",
            "需要同定义的整体活动加速度汇总值及测量来源。论文未给出完整设备处理协议，不能把普通手环、瞬时加速度、步数或运动分钟数默认换成该指标。仅在来源明确确认可比时使用paper-comparable。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {spec["key"]: None for spec in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM
    ratio = values[INPUT_KEY]
    target = targets.get(INPUT_KEY)
    result = evaluate(ratio)
    scenario = levers(ratio, target)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "",
             "仍在验证：已核对论文印出的两个阈值，但论文没有个人输入—输出算例。本报告仅作数值比较。", "",
             "## 你的数值比较", "",
             f"整体活动加速度与重力加速度之比：{ratio:g}，相当于 {result['activity_milligravity']:g} milli-gravity。", "",
             "| 研究结局 | 印出阈值（milli-gravity） | 你的位置 | 输入减阈值（milli-gravity） |",
             "|---|---:|---|---:|"]
    for disease, label in DISEASES.items():
        lines.append(f"| {label} | {result[disease + '_cutoff_milligravity']:g} | "
                     f"{LABELS[result[disease + '_position']]} | {result[disease + '_difference_milligravity']:+g} |")
    lines += ["", "两个阈值来自各自横断面曲线的最低点，分别比较，不能合成诊断线。等于印出值时单独显示，因为论文没有说明边界值的归组规则。",
              "阈值以上未观察到显著关联，不代表没有健康收益，也不代表活动有害。差值不是需要补足或减少的运动量。",
              "输入必须是来源已确认可比的整体活动加速度汇总值，不是原始三轴数据、含静态重力的加速度幅值、峰值、步数或运动时长。单位相同也不能证明设备处理方式相同。",
              "研究来自英国生物样本库，入组年龄为40–69岁；这些队列关联没有验证为跨设备或跨人群的个人预测方法。"]
    if target is not None:
        lines += ["", "## 你指定的假设值", "",
                  f"若同定义数值为 {target * MILLI_PER_UNIT:g} milli-gravity，与当前相差 {(target - ratio) * MILLI_PER_UNIT:+g} milli-gravity。"]
        for disease, label in DISEASES.items():
            lines.append(f"- {label}阈值比较：{LABELS[scenario['targets']['outputs'][disease + '_position']]}。")
        lines.append("这只是数值情景，不估算风险下降，也不是运动处方。")
    lines += ["", f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    (args.out / "levers.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
