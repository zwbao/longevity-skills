#!/usr/bin/env python3
"""Offline readout of a previously computed, uncorrected ECG age."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, HIGH_ERROR_THRESHOLD_YEARS, calculate

TITLE = "心电年龄偏差"


def report(out, measurements=None, age=None):
    manifest = skillkit.load_manifest(__file__)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "problems.json"):
        (out / filename).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(measurements, manifest)
    except (OSError, ValueError, AttributeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "raw_ecg_age_years", "原始心电预测年龄", "file",
            f"无法读取测量文件：{exc}。请提供 marker,value,unit 三列表格。",
        )])
    problems = list(collected.problems)
    age_value = None
    if age is None:
        problems += skillkit.check_scalar(manifest, "age", None)
    else:
        try:
            age_value = skillkit.parse_number(age)
        except (TypeError, ValueError):
            problems.append(skillkit.Problem(
                "age", "检查时实足年龄", "value", "实足年龄需要有限数值，单位为岁。",
            ))
        else:
            problems += skillkit.check_scalar(manifest, "age", age_value)

    if problems:
        destination = skillkit.write_problems(out, problems, TITLE, BOUNDARY)
        content = destination.read_text(encoding="utf-8").splitlines()
        content[1:1] = ["", *paper_card_lines(), ""]
        destination.write_text("\n".join(content) + "\n", encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    predicted = collected.values["raw_ecg_age_years"]
    outputs = calculate(predicted, age_value)
    high = outputs["deviation_group"] == "high_deviation"
    group = "超过研究高偏差界值" if high else "未超过研究高偏差界值"
    threshold = HIGH_ERROR_THRESHOLD_YEARS
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
             f"检查时实足年龄：{age_value:g} 岁；提供的原始心电预测年龄：{predicted:g} 岁。",
             f"有符号年龄偏差：{outputs['age_deviation_years']:+.6g} 年。",
             f"绝对年龄偏差：{outputs['absolute_age_deviation_years']:.6g} 年。",
             f"分档：{group}（绝对偏差严格大于 {threshold:g} 年；等于界值不属于高偏差）。",
             "",
             "这里使用已提供的、未经年龄偏倚校正的预测年龄。这个差值没有做年龄回归校正，不能当作论文的校正后年龄加速值。",
             "偏差可能受到年龄回归偏倚、传导异常或起搏节律等心电形态的影响；偏差的方向不能单独判断健康好坏。",
             "研究分档用于分析预测误差，不是临床诊断阈值，也不是疾病或死亡的概率。",
             "导联数量、模型版本、训练队列和校正方式会影响预测年龄；不同来源的年龄不能直接互换。"]
    if age_value < 18 or age_value > 100:
        lines += ["", "本次年龄位于本技能审慎提示范围之外（未满 18 岁或超过 100 岁）；计算仅供方法演示，研究分档的个人适用性未验证。"]
    lines += ["", f"边界: {BOUNDARY}"]
    skillkit.write_result(out, manifest, outputs)
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="同一次心电检查时的实足年龄，岁")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    return report(args.out, args.measurements, args.age)


if __name__ == "__main__":
    raise SystemExit(main())
