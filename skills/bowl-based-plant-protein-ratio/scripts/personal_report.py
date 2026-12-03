"""Compute a food-category volume ratio from a person's own dietary record."""
import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import APPROXIMATE_PEAK, BOUNDARY, STUDY_AGES, compute

TITLE = "按碗估计的植物蛋白食物占比"


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    problems = []
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems.extend(collected.problems)
        values = collected.values
        for name in collected.unmatched:
            problems.append(skillkit.Problem("", name, "unknown", f"未识别项目「{name}」，请使用模板中的食物类别名称。"))
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        values = {}
        problems.append(skillkit.Problem("measurements", "膳食记录", "file", f"无法读取膳食记录：{error}"))
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, "age", age))
        except ValueError:
            problems.append(skillkit.Problem("age", "年龄", "parse", "年龄需要是以岁计的有限数值。"))
    if args.sex is not None and args.sex.lower() not in {"male", "female", "other", "unknown", "男", "女", "其他", "未知"}:
        problems.append(skillkit.Problem("sex", "性别", "parse", "性别可填男、女、其他、未知或 male/female/other/unknown；不参与计算。"))
    if not problems and sum(values.values()) == 0:
        problems.append(skillkit.Problem("total_protein_food_volume", "蛋白食物总体积", "zero_denominator", "两类食物碗当量均为零，分母为零，无法计算占比；请核对实际摄入记录。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 2)[2]
        path.write_text("\n".join(card) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    plant = values["plant_food_bowl_equivalents"]
    animal = values["animal_food_bowl_equivalents"]
    outputs = compute(plant, animal)
    skillkit.write_result(args.out, manifest, outputs)
    ratio = outputs["plant_food_volume_ratio"]
    low, high = APPROXIMATE_PEAK
    body = [
        "## 你的膳食记录", "",
        f"植物蛋白食物：{plant:g} 碗当量/日；动物蛋白食物：{animal:g} 碗当量/日。两者必须使用同一个参照碗和同一记录期间。", "",
        f"植物蛋白食物体积占比 = {plant:g} ÷ ({plant:g} + {animal:g}) = {ratio:.4f}（{outputs['plant_food_volume_pct']:.2f}%）。", "",
        "植物类指豆类、豆制品等；动物类指肉、禽、鱼、蛋、奶制品等。这是两类食物的体积占比，不是蛋白质克数占比，也不是植物类占全部饮食的比例。", "",
        f"研究背景：论文在香港社区老年人中观察到，再认成绩关联曲线的峰值约在 {low:.2f}–{high:.2f}。这不是营养推荐量或健康分档；不据此评价你的记忆力，也不计算需要增加或减少多少食物。", "",
        "按碗自报摄入存在测量误差；研究是一次性横断面观察，关联较小，且没有进行多重检验校正。", "",
        "验证状态：仍在验证。已核对计算定义，但论文没有印出个人碗数与计算占比配对的算例。", "",
    ]
    if age is None:
        body += [f"未提供年龄。研究对象为 {STUDY_AGES[0]}–{STUDY_AGES[1]} 岁社区老年人；此处只作占比计算。", ""]
    elif not STUDY_AGES[0] <= age <= STUDY_AGES[1]:
        body += [f"你的年龄不在研究纳入的 {STUDY_AGES[0]}–{STUDY_AGES[1]} 岁范围内，研究中的记忆关联不能直接外推。", ""]
    body += [f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(card + body), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
