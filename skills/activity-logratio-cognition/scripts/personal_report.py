"""Daily average log-ratio and between-composition association contrasts."""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COEFFICIENTS, DAY_MINUTES, DOMAINS, KEYS, LABELS, TITLE


def problem(key, text):
    return skillkit.Problem(key, key, "input", text)


def composition_problems(days, source):
    problems = []
    for day, values in days.items():
        if any(v <= 0 for v in values.values()):
            problems.append(problem(day, f"{source} 第 {day} 日活动时长须大于零；论文未给出零值替代规则，不能自行加常数。"))
        if sum(values.values()) > DAY_MINUTES + 1e-9:
            problems.append(problem(day, f"{source} 第 {day} 日两类互斥活动合计超过一天，请检查单位和记录。"))
    return problems


def load_days(path, manifest, source, partial=False):
    if path is None:
        return {}, [problem(source, f"缺少{source}文件。")]
    try:
        rows = skillkit.read_rows(path)
    except (OSError, ValueError, UnicodeError, AttributeError, TypeError) as exc:
        return {}, [problem(source, f"无法读取{source}：{exc}")]
    if not rows:
        return {}, [problem(source, f"{source}没有测量记录。")]
    groups = {}
    problems = []
    for row in rows:
        day = row.get("day", "1")
        if not day:
            problems.append(problem(source, f"{source}存在空 day，请为每个有效日填写唯一标记。"))
        else:
            groups.setdefault(day, []).append(row)
    schema = copy.deepcopy(manifest)
    if partial:
        for spec in schema["inputs"]:
            if spec["from"] == "measurements":
                spec["required"] = False
    days = {}
    for day, group in groups.items():
        collected = skillkit.collect_measurements(group, schema)
        for p in collected.problems:
            problems.append(skillkit.Problem(p.key, p.label, p.kind, f"{source} 第 {day} 日：{p.message_zh}"))
        if collected.unmatched:
            problems.append(problem(day, f"{source} 第 {day} 日存在未识别指标：{'、'.join(collected.unmatched)}。"))
        # Reject repeated rows even if they happen to have identical values.
        if not collected.problems and not collected.unmatched and len(group) != len(collected.values):
            problems.append(problem(day, f"{source} 第 {day} 日有重复或空测量行，每项只保留一行。"))
        if not collected.values:
            problems.append(problem(day, f"{source} 第 {day} 日没有可用的活动时长。"))
        days[day] = collected.values
    problems.extend(composition_problems(days, source))
    return days, problems


def alr(days):
    # Average DAILY natural logs, never log of arithmetic mean times.
    return math.fsum(math.log(v[KEYS[0]]) - math.log(v[KEYS[1]])
                     for v in days.values()) / len(days)


def association_delta(change):
    return {f"{domain}_{model}_delta": coefficient * change
            for model, coefficients in COEFFICIENTS.items()
            for domain, coefficient in coefficients.items()}


def make_levers(current, targets):
    base = alr(current)
    n = len(current)
    sensitivity = []
    for day, values in current.items():
        for key, sign in zip(KEYS, (1, -1)):
            slope = sign / (n * values[key])
            sensitivity.append({"day": day, "key": key, "value": values[key], "unit": "min",
                                "alr_per_min": slope,
                                "association_per_min": association_delta(slope)})
    payload = {
        "schema": "longevity-levers/1", "model": "mvpa_low_lipa_average_logratio",
        "current": {"alr": base}, "sensitivity": sensitivity, "levers": [],
        "note_zh": "敏感度是对每天一个时长的数学偏导；单项情景只固定另一项已输入时长，未记录的其余日内活动需随总时间约束变化。这里没有规定时间从何处转移，也没有估计活动替代疗效。差值均为目标减当前，两模型分别解释。",
    }
    if targets:
        together = copy.deepcopy(current)
        for day, values in targets.items():
            for key, value in values.items():
                together[day][key] = value
                moved = copy.deepcopy(current)
                moved[day][key] = value
                valid = not composition_problems(moved, "单项目标")
                delta = alr(moved) - base if valid else None
                payload["levers"].append({
                    "day": day, "key": key, "from": current[day][key], "to": value,
                    "unit": "min", "feasible": valid,
                    "alr_delta": delta,
                    "association_delta": association_delta(delta) if valid else None,
                    "note_zh": "" if valid else "该目标单独达成时两类活动合计超过一天，故不计算。",
                })
        target_alr = alr(together)
        payload["targets"] = {"values": together, "alr": target_alr,
                              "alr_delta": target_alr - base,
                              "association_delta": association_delta(target_alr - base)}
    return payload


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--reference", type=Path, help="本人另一观察期，格式同测量文件")
    parser.add_argument("--targets", type=Path, help="当前记录的目标覆盖值，按 day 对齐，可只填部分项")
    parser.add_argument("--age")
    parser.add_argument("--sex", help="仅作上下文，不进入差值公式")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "levers.json"):
        (args.out / name).unlink(missing_ok=True)
    current, problems = load_days(args.measurements, manifest, "当前记录")
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
    except ValueError:
        problems.append(problem("age", "年龄不是有效数字，请按岁填写。"))
    else:
        problems += skillkit.check_scalar(manifest, "age", age)
    reference = targets = {}
    if args.reference is not None:
        reference, extra = load_days(args.reference, manifest, "参照记录")
        problems += extra
    if args.targets is not None:
        targets, extra = load_days(args.targets, manifest, "目标记录", partial=True)
        problems += extra
        unknown = set(targets) - set(current)
        if unknown:
            problems.append(problem("targets", f"目标 day 不在当前记录中：{'、'.join(sorted(unknown))}。"))
        elif not problems:
            together = copy.deepcopy(current)
            for day, values in targets.items():
                together[day].update(values)
            problems += composition_problems(together, "合并目标")
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = (args.out / "report.md").read_text().split("\n", 2)[2]
        (args.out / "report.md").write_text("\n".join(card) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    current_alr = alr(current)
    reference_alr = alr(reference) if reference else None
    delta = current_alr - reference_alr if reference else None
    outputs = {"current_alr": current_alr, "reference_alr": reference_alr,
               "alr_delta": delta, "valid_days": len(current)}
    outputs.update(association_delta(delta) if delta is not None else
                   {k: None for k in association_delta(0)})
    skillkit.write_result(args.out, manifest, outputs)
    levers = make_levers(current, targets)
    (args.out / "levers.json").write_text(json.dumps(levers, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    lines = card + ["## 你的记录", "",
        f"纳入 {len(current)} 个已确认有效日，逐日取自然对数后平均的 MVPA／低强度轻活动对数比为 {current_alr:.6f}。",
        "只适用于按照论文腕部加速度计计数阈值处理的记录，普通手环的运动分钟或自报活动不能直接代入。",
        "这是时长比例的读出，数值高低本身不作好坏分档。", ""]
    if reference:
        lines += [f"参照记录包含 {len(reference)} 个有效日；当前减参照的平均对数比差为 {delta:.6f}。",
                  "两组记录需采用同一测量协议。下表为认知标准化因子分数单位的关联差，假定模型调整变量相同；不是本人两次认知测验分数之差。", "",
                  "| 认知领域 | 模型 1：当前减参照 | 模型 2：当前减参照 |",
                  "| --- | ---: | ---: |"]
        for domain in DOMAINS:
            lines.append(f"| {LABELS[domain]} | {outputs[domain + '_model1_delta']:+.6f} | {outputs[domain + '_model2_delta']:+.6f} |")
    else:
        lines += ["没有参照记录，因此不计算认知关联差值；不把单次活动比例转换成个人认知分数。"]
    if targets:
        lines += ["", "## 目标情景", "", "以下为你填写的目标相对当前记录的数学情景，不是建议目标或疗效预测。", "",
                  "| 认知领域 | 模型 1：目标减当前 | 模型 2：目标减当前 |", "| --- | ---: | ---: |"]
        estimates = levers["targets"]["association_delta"]
        for domain in DOMAINS:
            lines.append(f"| {LABELS[domain]} | {estimates[domain + '_model1_delta']:+.6f} | {estimates[domain + '_model2_delta']:+.6f} |")
    lines += ["", "模型 1 调整年龄、性别、种族、BMI、教育和共病评分；模型 2 另调整步速。两模型分别报告，不能相加。年龄只用于核对研究适用范围；不重新拟合个体协变量。",
              "目标与敏感度没有规定其余日内活动如何重新分配，不能解释为固定分钟替代的效果。",
              "验证状态：草稿。全文和补充表列出了系数，但没有个人逐日输入对应的印出计算结果。",
              "", f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
