"""Offline comparison with a printed approximate ANGPTL8 reference position."""
import argparse
import csv
import io
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COHORT_AGE_YEARS, POSITION_ZH, REFERENCE_PG_ML, TITLE


def compute(value):
    position = ("above" if value > REFERENCE_PG_ML else
                "below" if value < REFERENCE_PG_ML else "at_reference")
    return {"angptl8_pg_ml": value, "reference_pg_ml": REFERENCE_PG_ML,
            "reference_position": position}


def problem(key, message):
    return skillkit.Problem(key, key, "invalid", message)


def collect(path, manifest):
    try:
        if path is not None:
            text = path.read_text(encoding="utf-8-sig")
            delimiter = "\t" if text[:2048].count("\t") > text[:2048].count(",") else ","
            if any(None in row for row in csv.DictReader(io.StringIO(text), delimiter=delimiter)):
                return {}, [problem("file", "测量行列数超过表头，请检查分隔符。")]
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError, csv.Error, TypeError, AttributeError) as exc:
        return {}, [problem("file", f"无法读取测量表：{exc}")]
    issues = list(collected.problems)
    issues.extend(problem("file", f"未识别项目「{name}」，请提供 ANGPTL8 绝对浓度。")
                  for name in collected.unmatched)
    return collected.values, issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="可选年龄，单位岁，仅作研究人群上下文")
    parser.add_argument("--sex", help="可选 male/female/男/女，仅作上下文")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    values, issues = collect(args.measurements, manifest)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            issues.extend(skillkit.check_scalar(manifest, "age", age))
        except (ValueError, TypeError):
            issues.append(problem("age", "年龄须是有限数值，单位岁。"))
    sex = {"male": "男", "female": "女", "男": "男", "女": "女"}.get(args.sex)
    if args.sex is not None and sex is None:
        issues.append(problem("sex", "性别上下文请填 male/female/男/女，或省略。"))
    if issues:
        path = skillkit.write_problems(args.out, issues, TITLE, BOUNDARY)
        first, rest = path.read_text().split("\n", 1)
        path.write_text(first + "\n\n" + "\n".join(paper_card_lines()) + "\n" + rest)
        skillkit.write_result(args.out, manifest, {o["key"]: None for o in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM
    result = compute(values["angptl8_pg_ml"])
    skillkit.write_result(args.out, manifest, result)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的结果", "",
             f"ANGPTL8：{result['angptl8_pg_ml']:g} pg/mL。",
             f"论文参考位置：约 {REFERENCE_PG_ML:g} pg/mL；{POSITION_ZH[result['reference_position']]}。",
             "这是与一个约略数值的比较；不是正常/异常、低危/高危或治疗目标。",
             "原文描述超过该约略位置后对预测年龄的效应增强，未给出精确变点、等号归属或邻近区间；"
             "靠近该位置的差异不能解释为生物学分界。",
             "低于该位置也不能推断衰老较慢、没有脂肪衰老或死亡风险较低。",
             "", "验证状态：仍在验证（draft）。未复现论文完整预测模型或一个已发表的个人分档算例。",
             "", "## 适用范围", "",
             "参考来自中国 4C 队列的人群模型分析，研究总体年龄范围为 23–98 岁。"
             "人体结果为观察性关联，动物与细胞机制不能直接变成人的干预效果。",
             "只接受报告上的 ANGPTL8 绝对浓度。不能把 Olink NPX、SomaScan RFU、基因表达或 ANGPTL3/8 复合物当作此浓度。",
             "正文未提供足以核对人体 ANGPTL8 检测平台、试剂和跨平台校准的信息；"
             "不同检测法的结果能否与此参考位置比较尚不确定。保留原报告的检测方法和采样条件。"]
    if age is not None:
        lines.append(f"年龄上下文：{age:g} 岁；不参与计算。")
        if not COHORT_AGE_YEARS[0] <= age <= COHORT_AGE_YEARS[1]:
            lines.append("你的年龄超出论文所述研究总体范围，比较只能视为数值位置记录。")
    if sex is not None:
        lines.append(f"性别上下文：{sex}；论文未给出本参考位置的性别分层值。")
    lines += ["", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
