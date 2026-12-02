"""Offline three-item oral-function exposure count, using manifest input checks."""

import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, CATEGORIES, CATEGORY_ZH, COMPONENTS,
                     EXPOSURE_POINTS, MAX_SCORE, MEASUREMENTS, STUDY_MIN_AGE)

TITLE = "口腔功能问题暴露累加分（ECS）"


def classify(score):
    return CATEGORIES[score]


def calculate(values):
    scores = {output: EXPOSURE_POINTS[values[key]] for key, output, _ in COMPONENTS}
    total = sum(scores.values())
    return {**scores, "ecs_score": total, "ecs_category": classify(total)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="可选实足年龄（岁），只提示适用性")
    parser.add_argument("--sex", help="可选男/女/其他/未知或male/female/other/unknown，不参与计分")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error, AttributeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "问卷表", "file", f"无法读取问卷表，请提供 marker,value,unit 格式的CSV：{exc}")])
    problems = list(collected.problems)
    for key in MEASUREMENTS:
        if key in collected.values and collected.values[key] not in EXPOSURE_POINTS:
            spec = skillkit.spec_by_key(manifest, key)
            problems.append(skillkit.Problem(key, spec["label_zh"], "category",
                f"{spec['label_zh']}只接受0或1；须按题目定义编码，不确定不能填0。"))
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, "age", age))
        except ValueError:
            problems.append(skillkit.Problem("age", "实足年龄", "parse", "年龄必须是有限数值（岁）。"))
    if args.sex is not None and args.sex.casefold() not in {
        "male", "female", "other", "unknown", "男", "女", "其他", "未知"
    }:
        problems.append(skillkit.Problem("sex", "性别", "category", "性别请填男、女、其他或未知，也可不填。"))
    heading = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 2)[2]
        path.write_text("\n".join(heading) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = calculate(collected.values)
    skillkit.write_result(args.out, manifest, outputs)
    report = heading + [
        "## 你的结果", "",
        f"口腔问题暴露累加分：**{outputs['ecs_score']} / {MAX_SCORE}**；"
        f"研究暴露分档：**{CATEGORY_ZH[outputs['ecs_category']]}**。", "",
        "| 项目 | 按研究定义的回答 | 得分 |", "| --- | --- | --- |",
        *[f"| {label} | {'暴露' if collected.values[key] else '未暴露'} | {outputs[output]} |"
          for key, output, label in COMPONENTS], "",
        "前两项中，经常或有时算暴露，很少或从不算未暴露；第三项中，差或一般算暴露，"
        "好、很好或极好算未暴露。前两项均须由口腔问题引起，时间范围是过去12个月。", "",
        "总分表示这三类问题中有几类符合研究的暴露定义。“无暴露”允许存在很少发生的症状，"
        "不表示口腔没有疾病；“高暴露”也不是衰弱或高跌倒风险的诊断。", "",
        "研究对象是加拿大社区居住的65岁及以上成年人，未提供独立外部验证。"
        "该分数不是脆弱性结局累加分（VCS），也不是预期寿命或生物年龄。",
    ]
    if age is not None and age < STUDY_MIN_AGE:
        report += ["", "你未满65岁，超出本研究人群；此处仅机械计算暴露数量，研究关联的适用性未验证。"]
    report += ["", f"边界: {BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
