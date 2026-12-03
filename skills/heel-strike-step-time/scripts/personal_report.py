#!/usr/bin/env python3
"""Time between consecutive contralateral heel strikes; standard library only."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, MAX_INTERVAL_S, PAIRS, PACE_LABELS, RECRUITMENT_MIN_AGE

TITLE = "足跟着地步时记录"


def step_times(values):
    return {f"{pace}_step_time_s": values[end] - values[start]
            if start in values and end in values else None
            for pace, (start, end) in PAIRS.items()}


def with_card(text):
    rows = text.splitlines()
    return "\n".join([rows[0], "", *paper_card_lines(), "", *rows[1:]]) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="年龄，仅用于说明研究人群适用范围")
    parser.add_argument("--sex", help="female/male/other/unknown，仅记录背景")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "problems.json", "report.md"):
        (args.out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error, AttributeError) as error:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "着地时间记录", "format",
            f"无法读取测量文件；请提供 item,value,unit 三列表格。原因：{error}")])
    problems = list(collected.problems)
    values = collected.values
    age = None
    if args.age is not None:
        try:
            age = float(args.age)
            problems += skillkit.check_scalar(manifest, "age", age)
        except ValueError:
            problems.append(skillkit.Problem("age", "年龄", "format", "年龄须为数值（岁）。"))
    sexes = {"female": "女性", "male": "男性", "other": "其他", "unknown": "未说明"}
    if args.sex is not None and args.sex not in sexes:
        problems.append(skillkit.Problem("sex", "性别", "format", "性别请填 female、male、other 或 unknown。"))
    for pace, (start, end) in PAIRS.items():
        supplied = [key for key in (start, end) if key in values]
        if len(supplied) == 1:
            missing = end if start in values else start
            spec = skillkit.spec_by_key(manifest, missing)
            problems.append(skillkit.Problem(missing, spec["label_zh"], "missing",
                f"{PACE_LABELS[pace]}需要同一段记录中连续两次异侧脚跟着地时间；缺少{spec['label_zh']}。"))
        if len(supplied) == 2 and not 0 < values[end] - values[start] <= MAX_INTERVAL_S:
            problems.append(skillkit.Problem(end, "相邻异侧着地间隔", "range",
                f"{PACE_LABELS[pace]}下一次异侧着地必须晚于起始事件，且间隔不超过 {MAX_INTERVAL_S} 秒。"
                "请核对时间顺序、单位、是否跨过停顿或漏掉脚步；这是输入核查范围，不是衰弱切点。"))
    if not problems and not any(start in values and end in values for start, end in PAIRS.values()):
        problems.append(skillkit.Problem("ss_heel_strike_s", "足跟着地时间", "missing",
            "请至少提供自选步行或最快舒适步行中的一对相邻异侧脚跟着地时间，单位为 s 或 ms。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(with_card(path.read_text()), encoding="utf-8")
        print(path)
        return skillkit.EXIT_INPUT_PROBLEM
    outputs = step_times(values)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的步时", ""]
    if age is not None:
        lines.append(f"年龄：{age:g} 岁。")
    if args.sex is not None:
        lines.append(f"性别：{sexes[args.sex]}。")
    for pace, (start, end) in PAIRS.items():
        value = outputs[f"{pace}_step_time_s"]
        if value is None:
            lines.append(f"- {PACE_LABELS[pace]}：未提供成对记录，没有计算。")
        else:
            lines.append(f"- {PACE_LABELS[pace]}：{values[start]:.6g} 秒 → {values[end]:.6g} 秒；"
                         f"单步步时 {value:.6g} 秒。")
    lines += ["", "步时是从一只脚脚跟着地到紧接着另一只脚脚跟着地的时间。"
              "同一只脚两次着地是跨步周期，不能当作这里的一步。这里只描述选定的一步，不代表整段步行的平均值。",
              "", "这些事件需要事先由人工或已有测量流程确认。时间戳本身不能证明脚别正确、没有漏步，"
              "也不能检查拐杖或助行器造成的遮挡。自选与最快舒适步行分开记录；只整理已有记录，无需为计算重新尝试快走。",
              "", "本报告没有正常/异常分档。论文中的组均值和方法一致性回归线不是个人诊断切点、校正公式或个人误差范围。"]
    if age is not None and age < RECRUITMENT_MIN_AGE:
        lines += ["", f"你的年龄不在论文招募年龄范围（{RECRUITMENT_MIN_AGE} 岁及以上）内；"
                  "时间差仍可计算，但不能据此声称该研究验证了你所属人群。"]
    lines += ["", f"边界: {BOUNDARY}"]
    path = args.out / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, outputs)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
