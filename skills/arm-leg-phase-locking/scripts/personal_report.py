#!/usr/bin/env python3
"""Compute bout PLV from processed kinematics, not raw IMUs or step counts."""
import argparse
import csv
from pathlib import Path

import numpy as np

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, INPUT_UNITS, MEASUREMENT_KEYS, PROTOCOL,
                     SAMPLE_RATES_HZ, TIME_ATOL_S, TIME_RTOL, TITLE,
                     phase_locking_value)


def problem(key, message, kind="format"):
    return skillkit.Problem(key, key, kind, message)


def read_signals(path, manifest):
    """Adapt each wide sample to skillkit, without unit guessing or imputation."""
    if path is None:
        return None, [problem("measurements", "缺少个人同步角度CSV；需要time_s、arm_swing_rad、foot_pitch_rad三列。", "missing")]
    samples = []
    try:
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, [])
            if len(header) != len(MEASUREMENT_KEYS) or set(header) != set(MEASUREMENT_KEYS):
                return None, [problem("measurements", "CSV表头必须且只能包含time_s,arm_swing_rad,foot_pitch_rad，各一次；时间为秒，角度为弧度，不能使用度数列。", "unit_or_header")]
            for line, row in enumerate(reader, 2):
                if len(row) != len(header):
                    return None, [problem("measurements", f"第{line}行列数错误或为空行；不能删点后拼接。")]
                entries = [{"marker": key, "value": raw, "unit": INPUT_UNITS[key]}
                           for key, raw in zip(header, row)]
                collected = skillkit.collect_measurements(entries, manifest)
                if collected.problems:
                    for item in collected.problems:
                        item.message_zh = f"第{line}行：" + item.message_zh
                    return None, collected.problems
                samples.append([collected.values[key] for key in MEASUREMENT_KEYS])
    except (OSError, UnicodeError, csv.Error) as exc:
        return None, [problem("measurements", f"无法读取个人CSV：{exc}", "file")]
    if len(samples) < 3:
        return None, [problem("measurements", "至少需要3个完整同步采样点；这只是数学最低要求，不代表临床充分性。", "missing")]
    data = np.asarray(samples, dtype=float)
    times = data[:, 0]
    dt = np.diff(times)
    if abs(times[0]) > TIME_ATOL_S:
        return None, [problem("time_s", "时间必须以该连续片段起点为0秒。", "time")]
    if np.any(dt <= 0) or not np.allclose(dt, dt[0], rtol=TIME_RTOL, atol=TIME_ATOL_S):
        return None, [problem("time_s", "时间戳须严格递增且等间隔；存在重复、缺点或不规则采样，不能自动插值或补点。", "time")]
    if not any(np.isclose(dt[0], 1 / rate, rtol=TIME_RTOL, atol=TIME_ATOL_S) for rate in SAMPLE_RATES_HZ):
        return None, [problem("time_s", "本技能只接受论文使用的100或200Hz同步运动学记录。", "sampling")]
    return data, []


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--protocol")
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    data, problems = read_signals(args.measurements, manifest)
    if args.protocol != PROTOCOL:
        problems.append(problem("protocol", "请核实数据已完成姿态重建、同步和连续直线步行分段，且为左臂配右足或右臂配左足；核实后填写--protocol " + PROTOCOL + "。原始IMU、普通腕表汇总或同侧配对不能直接计算。", "protocol"))
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, "age", age)
        except ValueError:
            problems.append(problem("age", "年龄须为有限的岁数。", "number"))
    if args.sex is not None and args.sex not in ("male", "female", "男", "女"):
        problems.append(problem("sex", "可选性别应为male/female/男/女；性别不参与公式。"))
    outputs = {item["key"]: None for item in manifest["outputs"]}
    if not problems:
        try:
            outputs = {
                "arm_leg_plv": phase_locking_value(data[:, 1], data[:, 2]),
                "sample_count": len(data),
                "elapsed_time_s": data[-1, 0] - data[0, 0],
            }
        except ValueError as exc:
            problems.append(problem("angles", str(exc), "signal"))
    args.out.mkdir(parents=True, exist_ok=True)
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        skillkit.write_problems(args.out, problems, TITLE, BOUNDARY.removeprefix("边界: "))
        skillkit.write_result(args.out, manifest, {key: None for key in outputs})
        lines = card + ["## 输入没有通过检查", "", "这次没有计算。", ""]
        lines += [f"- {item.message_zh}" for item in problems]
        lines += ["", BOUNDARY]
        (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / "problems.json").unlink(missing_ok=True)
    lines = card + [
        "## 你的结果", "",
        f"本次同步记录有{outputs['sample_count']}个点，首末点间时长{outputs['elapsed_time_s']:.3f}秒。",
        f"该片段、该对侧臂腿组合的相位锁定值（PLV）：**{outputs['arm_leg_plv']:.6f}**。", "",
        "PLV越接近1，表示这个片段内臂腿相位差越一致；接近0表示相位差分散。它不表示摆幅大小，也不是健康分数。",
        "没有经本研究确定的个人诊断切点，不作正常/异常分档；不能把一个片段等同于全天或整个人的步态。",
        "短片段、片段端点、未校正的角度偏移和上游处理差异都可能影响结果。本次未去均值、额外滤波、补点或合并步行片段。",
        "当前计算从已处理角度开始，未重建原始传感器姿态或核实上游转弯排除。年龄、性别不改变公式。",
        "技能为暂定版：预印本，未经同行评审；没有公开的逐样本输入与对应数值结果可复现，软件检查不等于作者算法的临床验证。",
        "", BOUNDARY,
    ]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
