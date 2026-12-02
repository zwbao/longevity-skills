#!/usr/bin/env python3
"""A calibrated, single-cycle 2D subset of the published AutoGaitA method."""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
import presets as P


def normalization_groups(length, bins):
    """Contiguous compression / evenly distributed repetition (AutoGaitA)."""
    if length < 1 or bins < 1:
        raise ValueError("周期及目标分箱长度必须为正整数。")
    if length >= bins:
        quotient, remainder = divmod(length, bins)
        sizes = [quotient + (i < remainder) for i in range(bins)]
        groups, start = [], 0
        for size in sizes:
            groups.append(list(range(start, start + size)))
            start += size
        return groups
    extra = bins - length
    # np.linspace(0, length - 1, extra).astype(int), without numpy dependency.
    repeated = [0] if extra == 1 else [
        math.floor(i * (length - 1) / (extra - 1)) for i in range(extra)
    ]
    return [[index] for index in sorted([*range(length), *repeated])]


def normalize_cycle(values, bins):
    return [sum(values[j] for j in group) / len(group)
            for group in normalization_groups(len(values), bins)]


def angle_degrees(center, lower, upper):
    a = (lower[0] - center[0], lower[1] - center[1])
    b = (upper[0] - center[0], upper[1] - center[1])
    denominator = math.hypot(*a) * math.hypot(*b)
    if denominator == 0:
        raise ValueError("相邻关节点重合，节段长度为零，无法计算夹角。")
    cosine = sum(x * y for x, y in zip(a, b)) / denominator
    return math.degrees(math.acos(min(1.0, max(-1.0, cosine))))


def problem(key, message, kind="format"):
    return skillkit.Problem(key, key, kind, message)


def load_frames(path, manifest):
    if path is None:
        return [], [problem("measurements", "缺少自己的逐帧坐标 CSV，需包含 frame,item,value,unit。", "missing")]
    try:
        rows = skillkit.read_rows(path)
    except (OSError, ValueError, TypeError, AttributeError, csv.Error) as exc:
        return [], [problem("measurements", f"无法读取坐标 CSV：{exc}。", "file")]
    if not rows or not {"frame", "item", "value", "unit"} <= set(rows[0]):
        return [], [problem("measurements", "坐标表不能为空，且必须有 frame,item,value,unit 四列。", "header")]
    grouped, errors = {}, []
    for line, row in enumerate(rows, 2):
        frame = row.get("frame", "")
        if not frame.isascii() or not frame.isdigit():
            errors.append(problem("frame", f"第 {line} 行 frame 需为从 0 开始的整数编号。"))
            continue
        grouped.setdefault(int(frame), []).append((line, row))
    indices = list(grouped)
    if indices != list(range(len(indices))):
        errors.append(problem("frame", "帧应按 0,1,2,… 连续排列，不能遗漏、倒序或混入其他周期。"))
    if len(indices) < 3:
        errors.append(problem("frame", "需至少两个周期内采样帧，再加下次同侧离地的边界帧。", "missing"))
    alias_index = skillkit.alias_index(skillkit.input_specs(manifest))
    frames = []
    for frame, indexed_rows in grouped.items():
        seen = set()
        for line, row in indexed_rows:
            # Matching stays in skillkit; no independent alias or unit table.
            hit = next((alias_index[v] for v in skillkit.name_variants(row["item"])
                        if v in alias_index), None)
            if hit:
                key = hit[0]["key"]
                if key in seen:
                    errors.append(problem(key, f"第 {line} 行：帧 {frame} 的 {key} 重复，即使数值相同也应只保留一次。", "duplicate"))
                seen.add(key)
            if not row["item"]:
                errors.append(problem("item", f"第 {line} 行缺少测量名称。", "missing"))
        collected = skillkit.collect_measurements([r for _, r in indexed_rows], manifest)
        for issue in collected.problems:
            errors.append(skillkit.Problem(issue.key, issue.label, issue.kind,
                                           f"帧 {frame}：{issue.message_zh}"))
        for name in collected.unmatched:
            errors.append(problem(name, f"帧 {frame} 的测量名「{name}」未识别，请核对四个关节点及 x/y 名称。"))
        frames.append(collected.values)
    if errors:
        return [], errors
    times = [r["time_s"] for r in frames]
    increments = [b - a for a, b in zip(times, times[1:])]
    if any(dt <= 0 for dt in increments):
        errors.append(problem("time_s", "时间戳必须严格递增，不能重复或倒序。"))
    elif any(not math.isclose(dt, increments[0], rel_tol=P.TIME_RTOL,
                             abs_tol=P.TIME_ATOL) for dt in increments):
        errors.append(problem("time_s", "采样间隔不一致。请核对原始帧及时间戳；本方法不会自动补齐缺帧。"))
    for frame, row in enumerate(frames):
        for center, lower, upper in (("knee", "ankle", "hip"), ("ankle", "midfoot", "knee")):
            point = lambda j: (row[f"{j}_x_mm"], row[f"{j}_y_mm"])
            try:
                angle_degrees(point(center), point(lower), point(upper))
            except ValueError as exc:
                errors.append(problem(center, f"帧 {frame}：{exc}"))
    if max(r["midfoot_x_mm"] for r in frames[:-1]) <= frames[0]["midfoot_x_mm"]:
        errors.append(problem("midfoot_x_mm", "周期内没有向前的足端位移，请核对前进方向、长度标定和离地边界；不支持跑台坐标。"))
    return frames, errors


def compute(frames, bins):
    end_time = frames[-1]["time_s"]
    cycle = frames[:-1]  # Boundary is the NEXT toe-off, not this cycle's sample.
    times = [r["time_s"] for r in cycle]
    columns = {key: [r[key] for r in cycle] for key in P.INPUT_UNITS if key != "time_s"}
    foot_x = columns["midfoot_x_mm"]
    stride, duration = P.stride_readout(times, foot_x)
    oscillation = P.hip_oscillation(times, columns["hip_y_mm"], end_time)
    for center, lower, upper in (("knee", "ankle", "hip"), ("ankle", "midfoot", "knee")):
        def point(i, joint):
            return (columns[f"{joint}_x_mm"][i], columns[f"{joint}_y_mm"][i])
        columns[f"{center}_angle_deg"] = [
            angle_degrees(point(i, center), point(i, lower), point(i, upper))
            for i in range(len(cycle))
        ]
    result = {"stride_length_mm": stride, "stride_to_peak_s": duration,
              "cycle_duration_s": end_time - times[0],
              "hip_oscillation_first_half_mm": oscillation,
              "normalized_bins": bins, "sample_frames": len(cycle),
              "normalized_profile_csv": "normalized_cycle.csv"}
    for joint in ("ankle", "knee"):
        for stat, func in (("min", min), ("max", max)):
            result[f"{joint}_angle_{stat}_deg"] = func(columns[f"{joint}_angle_deg"])
    origin = min(foot_x)
    for joint in P.JOINTS:
        key = f"{joint}_x_mm"
        columns[key] = [x - origin for x in columns[key]]
    normalized = {key: normalize_cycle(values, bins) for key, values in columns.items()}
    profile = [{"cycle_percent": 100 * (i + 1) / bins,
                **{key: values[i] for key, values in normalized.items()}}
               for i in range(bins)]
    return result, profile


def report(result, age, sex, manifest):
    lines = [f"# {P.TITLE}", "", *paper_card_lines(), "", "## 本次测量", "",
             "输入是一条腿的一个完整步周期；末帧为下次同侧离地，仅用于界定结束时间。", ""]
    if age is not None or sex:
        context = []
        if age is not None:
            context.append(f"年龄 {age:g} 岁")
        if sex:
            context.append("性别 " + {"female": "女", "male": "男", "other": "其他", "unknown": "未说明"}[sex])
        lines += ["记录信息：" + "，".join(context) + "。这些信息不改变测量结果。", ""]
    lines += ["| 指标 | 结果 |", "|---|---:|"]
    labels = {s["key"]: s for s in manifest["outputs"]}
    for key, value in result.items():
        if key == "normalized_profile_csv":
            continue
        unit = labels[key].get("unit", "")
        shown_unit = {"1": "", "deg": "°"}.get(unit, unit)
        lines.append(f"| {labels[key]['label_zh']} | {value:.6g} {shown_unit} |")
    lines += ["", "步幅是足中点从起点到周期内最大前进位置的距离；到峰值的时间与完整步周期时长不同。",
              "膝、踝数值是相邻节段的内角；髋振幅取周期前半段原始采样的高度最大值与最小值之差。",
              "", "[查看归一化坐标和角度曲线数据](normalized_cycle.csv)。曲线 x 已统一平移原点，y 是输入的地面标定高度。",
              "重复样本或合并均值只统一曲线长度，不增加采样分辨率；表中的极值仍来自重采样前的数据。",
              "", "## 如何理解", "",
              "这里只描述这一次行走。比较两次记录时，应保持相机视角、长度标定、追踪点、步周期边界和行走条件一致。",
              "算法核对复现了论文印出的周期归一化示例；没有据此验证完整人体病例输出，也没有临床正常值或年龄分档。",
              "步幅较短或角度较小不能单独说明推进力下降或衰老加快；录像追踪误差也会改变结果。",
              "", "边界：" + P.BOUNDARY, ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=P.TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--bins", default=str(P.DEFAULT_BINS))
    parser.add_argument("--age")
    parser.add_argument("--sex")
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    # Clear only files this command owns, including stale successful results.
    for name in P.OWN_OUTPUTS:
        (args.out / name).unlink(missing_ok=True)
    errors, age = [], None
    try:
        bins = int(args.bins)
        errors += skillkit.check_scalar(manifest, "bins", bins)
    except ValueError:
        bins = P.DEFAULT_BINS
        errors.append(problem("bins", "归一化分箱数必须是整数。", "parse"))
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            errors += skillkit.check_scalar(manifest, "age", age)
        except ValueError:
            errors.append(problem("age", "年龄必须是有限数值，单位为岁。", "parse"))
    if args.sex is not None and args.sex not in ("female", "male", "other", "unknown"):
        errors.append(problem("sex", "性别可填写 female、male、other 或 unknown。"))
    frames, frame_errors = load_frames(args.measurements, manifest)
    errors += frame_errors
    if errors:
        path = skillkit.write_problems(args.out, errors, P.TITLE, P.BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join([f"# {P.TITLE}", "", *paper_card_lines(), "", body])
                        .replace("边界: ", "边界："), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    result, profile = compute(frames, bins)
    with (args.out / "normalized_cycle.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(profile[0]))
        writer.writeheader()
        writer.writerows(profile)
    skillkit.write_result(args.out, manifest, result)
    (args.out / "report.md").write_text(report(result, age, args.sex, manifest), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
