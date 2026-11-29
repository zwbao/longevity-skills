"""Read a laboratory-normalised postmortem DLPFC lipid panel; report six ratios."""
import argparse
import csv
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, DENOMINATOR, INPUT_KEYS, NORMALIZATION,
                     RATIOS, SPECIMEN, TITLE)


def read_inputs(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError, csv.Error) as exc:
        return {}, [skillkit.Problem("lipids", "脑脂质表", "file", f"无法读取脑脂质表：{exc}")]
    problems = list(collected.problems)
    if collected.unmatched:
        problems.append(skillkit.Problem("lipids", "脑脂质表", "unknown",
            "存在无法识别的项目：" + "、".join(collected.unmatched) + "。请提供同一份样本的七项归一化信号。"))
    # For these experimental measurements even a canonical key needs an explicit unit.
    for key, source in collected.sources.items():
        if not source["unit"].strip():
            problems.append(skillkit.Problem(key, key, "unit_missing",
                f"{source['name']} 缺少单位；确认是完成双重归一化的信号后，单位列填写 score。"))
    for key, value in collected.values.items():
        if value <= 0:
            problems.append(skillkit.Problem(key, key, "nonpositive",
                f"{key} 必须为已检出的正值；零或未检出值不能用于本面板，请核对原实验报告，不要填零。"))
    return collected.values, problems


def calculate(values):
    return {output: values[numerator] / values[DENOMINATOR] for output, numerator in RATIOS}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lipids", type=Path)
    parser.add_argument("--specimen", help=f"样本来源，必须为 {SPECIMEN}")
    parser.add_argument("--normalization", help=f"实验室预处理，必须为 {NORMALIZATION}")
    parser.add_argument("--age", help="可选上下文，不进入比值计算")
    parser.add_argument("--sex", help="可选上下文，不进入比值计算")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    values, problems = read_inputs(args.lipids, manifest)
    if args.specimen != SPECIMEN:
        problems.append(skillkit.Problem("specimen", "样本来源", "specimen",
            "缺少或不适用的样本来源。仅接受尸检背外侧前额叶皮层（postmortem-dlpfc）；血液、血清或饮食数据不能代替。"))
    if args.normalization != NORMALIZATION:
        problems.append(skillkit.Problem("normalization", "归一化状态", "normalization",
            "需实验室确认七项信号已按组织重量及各自氘代内标归一化（tissue-weight-and-internal-standard），保持同一导出尺度；原始峰面积、仅按组织重量归一化、对数或 z 分数不可替代。"))
    result = {}
    if not problems:
        result = calculate(values)
        if any(not math.isfinite(v) or v <= 0 for v in result.values()):
            problems.append(skillkit.Problem(DENOMINATOR, "归一化信号尺度", "numeric",
                "输入尺度导致比值溢出或下溢；请核对实验室导出值及统一尺度，本次不输出比值。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 2)[2]
        path.write_text("\n".join(card) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    body = ["## 样本比值", "", "样本：尸检背外侧前额叶皮层。以下均为归一化信号的无量纲比值。", "",
            "| 比值 | 结果 |", "| --- | ---: |"]
    for output, numerator in RATIOS:
        body.append(f"| {numerator.split('_')[0].upper()}/AA | {result[output]:.8g} |")
    body += ["", "每项计算均为该脂质的归一化峰面积除以同一样本 AA 的归一化峰面积；没有换算为绝对浓度。", "",
             "EPA/AA、DHA/AA、DPA/AA 描述脂肪酸前体的相对丰度；TXB2/AA、LTB4/AA、LXA4/AA 描述与 AA 代谢分支有关的相对信号。这些比值不是酶活性或代谢通量的直接测量，也没有个人正常范围。", "",
             "验证状态：draft（暂定）。已核查正文和全部补充方法、表格及图，未找到同一个体的归一化信号与比值配对算例；此处只按已公布的比值定义计算。", "",
             "## 输入核对", "", "score 在输入表中仅标记实验室归一化信号的任意尺度，不表示认知得分。所有信号须使用相同的组织重量单位和兼容的内标处理及导出尺度。", "",
             "| 脂质 | 已归一化信号 |", "| --- | ---: |"]
    for key in INPUT_KEYS:
        body.append(f"| {key.split('_')[0].upper()} | {values[key]:.8g} |")
    body += ["", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(card + body), encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
