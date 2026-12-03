#!/usr/bin/env python3
"""Evaluate equation (1) on one person's already extracted neighborhood statistics.

CSV marker format: p_a_fraction|A or p_ab_fraction|A|B. All global
communities and all ordered pair probabilities, including zeros, are required.
Name aliases, number parsing, unit conversions and ranges are owned by skillkit.
"""
from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path
import re

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, PROBABILITY_TOLERANCE, TITLE


def problem(key, message, kind="structure"):
    return skillkit.Problem(key, key, kind, message)


def read_probabilities(path, manifest):
    weights, pairs, problems = {}, {}, []
    try:
        # skillkit deliberately tolerates extra cells; this matrix contract cannot.
        if path:
            text = path.read_text(encoding="utf-8-sig")
            delimiter = "\t" if text[:2048].count("\t") > text[:2048].count(",") else ","
            raw_rows = [r for r in csv.reader(io.StringIO(text), delimiter=delimiter, strict=True) if r]
            if (not raw_rows or [x.strip() for x in raw_rows[0]] != ["marker", "value", "unit"]
                    or any(len(r) != 3 for r in raw_rows[1:])):
                return weights, pairs, [problem("measurements", "CSV 须使用 marker,value,unit 表头，每行恰好三列。", "header")]
        rows = skillkit.read_rows(path) if path else []
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        return weights, pairs, [problem("measurements", f"无法读取个人概率 CSV：{exc}", "file")]
    if not rows:
        return weights, pairs, [problem("measurements", "缺少个人全脑社区占比和指定邻域的完整配对比例表。", "missing")]
    index = skillkit.alias_index(skillkit.input_specs(manifest))
    for number, row in enumerate(rows, start=2):
        if set(row) != {"marker", "value", "unit"} or any(v is None for v in row.values()):
            problems.append(problem(f"row_{number}", f"第 {number} 行须使用 marker,value,unit 三列。", "header"))
            continue
        parts = row["marker"].strip().split("|")
        hit = next((index[v] for v in skillkit.name_variants(parts[0]) if v in index), None)
        if not hit:
            problems.append(problem(f"row_{number}", f"第 {number} 行未知指标：{parts[0]}。"))
            continue
        spec = hit[0]
        expected = 2 if spec["key"] == "p_a_fraction" else 3
        if len(parts) != expected or any(not re.fullmatch(r"[A-Za-z0-9_-]+", p) for p in parts[1:]):
            problems.append(problem(f"row_{number}", f"第 {number} 行社区编号格式错误；使用 指标|A 或 指标|A|B。"))
            continue
        # Force an explicit unit even for canonical keys: 1 and % can both be plausible.
        if not row["unit"].strip():
            problems.append(problem(f"row_{number}", f"第 {number} 行缺少单位；比例填 1，百分数填 %。", "unit_missing"))
            continue
        collected = skillkit.collect_measurements(
            [{"marker": parts[0], "value": row["value"], "unit": row["unit"]}],
            {"inputs": [spec]},
        )
        for p in collected.problems:
            problems.append(problem(f"row_{number}:{p.key}", f"第 {number} 行：{p.message_zh}", p.kind))
        if collected.problems:
            continue
        value = collected.values[spec["key"]]
        key = parts[1] if expected == 2 else (parts[1], parts[2])
        container = weights if expected == 2 else pairs
        if key in container:
            problems.append(problem(f"row_{number}", f"第 {number} 行重复提交 {row['marker']}；每项只能出现一次。", "duplicate"))
        else:
            container[key] = value
    if problems:
        return weights, pairs, problems
    if not weights or not pairs:
        problems.append(problem("measurements", "全脑社区占比和邻域配对比例都必须提供。", "missing"))
        return weights, pairs, problems
    if any(p <= 0 for p in weights.values()):
        problems.append(problem("p_a_fraction", "全脑表只能列实际存在的社区，占比必须大于零。", "range"))
    if not math.isclose(math.fsum(weights.values()), 1, rel_tol=0, abs_tol=PROBABILITY_TOLERANCE):
        problems.append(problem("p_a_fraction", "全脑所有社区占比之和必须为 1；不会自动重新归一化。"))
    expected_pairs = {(a, b) for a in weights for b in weights}
    missing, extra = expected_pairs - pairs.keys(), pairs.keys() - expected_pairs
    if missing:
        shown = ", ".join(f"{a}|{b}" for a, b in sorted(missing)[:12])
        problems.append(problem("p_ab_fraction", f"缺少 {len(missing)} 项配对比例（含零值也需填写）：{shown}。", "missing"))
    if extra:
        problems.append(problem("p_ab_fraction", "配对表含有全脑社区表中没有的社区编号。"))
    if not math.isclose(math.fsum(pairs.values()), 1, rel_tol=0, abs_tol=PROBABILITY_TOLERANCE):
        problems.append(problem("p_ab_fraction", "整个配对矩阵的比例之和必须为 1；不能对每行单独归一化。"))
    if not missing and not extra:
        if any(not math.isclose(pairs[a, b], pairs[b, a], rel_tol=0,
                                abs_tol=PROBABILITY_TOLERANCE) for a, b in pairs):
            problems.append(problem("p_ab_fraction", "相邻关系无方向，完整配对矩阵应对称：p_ab = p_ba。"))
    return weights, pairs, problems


def entropy(weights, pairs):
    """Eq. (1), natural logarithm; zero-probability terms use their zero limit."""
    return -math.fsum(weights[a] * p * math.log(p) for (a, b), p in pairs.items() if p > 0)


def add_card(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join([lines[0], "", *paper_card_lines(), "", *lines[1:]]) + "\n", encoding="utf-8")


def report(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for filename in ("report.md", "result.json", "problems.json"):
        (out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    weights, pairs, problems = read_probabilities(args.measurements, manifest)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, "age", age)
        except ValueError:
            problems.append(problem("age", "实足年龄必须是有限数值（岁）。", "parse"))
    if args.sex is not None and args.sex not in ("female", "male", "other", "女", "男", "其他"):
        problems.append(problem("sex", "性别可填写 female、male、other、女、男或其他；也可省略。"))
    if problems:
        path = skillkit.write_problems(out, problems, TITLE, BOUNDARY)
        add_card(path)
        return skillkit.EXIT_INPUT_PROBLEM
    value = entropy(weights, pairs)
    skillkit.write_result(out, manifest, {"spatial_entropy_nats": value})
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
             f"- 指定邻域的加权空间熵 H_O：{value:.8g}（自然对数尺度，nats）。",
             f"- 本次使用全脑 {len(weights)} 个社区的占比与完整邻域配对矩阵。",
             "- 验证状态：尚未复现论文印出的个人输入—输出示例；目前为研究性暂定实现。",
             "", "## 如何理解", "",
             "该数按正文式（1）计算，描述指定邻域内脑网络社区的空间组织。"
             "它不是全脑平均值，也没有可用于个人判断正常、异常或衰老程度的临床切点。",
             "只有来自同一套影像预处理、社区划分、掩膜和邻域定义的数据才适合比较。"
             "计算依赖你提供的概率表，程序无法确认其是否覆盖全脑或是否正确对应某个体素。",
             "论文观察到老年人部分脑区的熵与身体功能及体重指数相关；"
             "这些人群关联不能换算成你的身体功能评分、脑龄或干预收益。"]
    if age is not None:
        lines += ["", f"你提供的年龄为 {age:g} 岁，仅作背景，不进入公式。"]
    if args.sex is not None:
        lines += [f"你提供的性别为 {args.sex}，仅作背景，不进入公式。"]
    lines += ["", f"边界: {BOUNDARY}"]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path, help="个人单一邻域的概率 CSV")
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--out", default="out")
    return report(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
