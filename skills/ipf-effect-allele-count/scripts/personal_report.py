"""Offline, complete-panel IPF effect allele count with skillkit validation."""

import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ALLELES, BOUNDARY, INPUTS, MAX_COUNT

TITLE = "IPF 17位点风险等位基因计数"


def calculate(values):
    return {"effect_allele_count": sum(int(values[key]) for key in INPUTS)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path, help="marker,value,unit CSV；全部17个位点的风险等位基因拷贝数")
    parser.add_argument("--age", help="可选年龄（岁），不参与计分")
    parser.add_argument("--sex", help="可选性别，不参与计分")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error, AttributeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "等位基因拷贝数表", "file",
            f"无法读取输入表，请提供 marker,value,unit 格式的 CSV：{exc}")])
    problems = list(collected.problems)
    for key in INPUTS:
        if key in collected.values and not collected.values[key].is_integer():
            spec = skillkit.spec_by_key(manifest, key)
            problems.append(skillkit.Problem(key, spec["label_zh"], "integer",
                f"{spec['label_zh']}必须为0、1或2；不接受插补剂量、小数或人群频率。"))
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, "age", age))
        except ValueError:
            problems.append(skillkit.Problem("age", "实足年龄", "parse", "实足年龄须为有限数值（岁）。"))
    if args.sex is not None and args.sex.casefold() not in {
        "male", "female", "other", "unknown", "男", "女", "其他", "未知"
    }:
        problems.append(skillkit.Problem("sex", "性别", "category", "性别请填男、女、其他或未知，也可不提供。"))
    heading = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        report_path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = report_path.read_text(encoding="utf-8").split("\n", 2)[2]
        report_path.write_text("\n".join(heading) + "\n" + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = calculate(collected.values)
    skillkit.write_result(args.out, manifest, outputs)
    report = heading + [
        "## 你的结果", "",
        f"风险等位基因总数（EAC）：**{outputs['effect_allele_count']}**。",
        f"已纳入全部 {len(ALLELES)} 个位点；每个风险等位基因计一次，理论范围为 0–{MAX_COUNT}。", "",
        "| 位点 | 论文风险等位基因 | 另一等位基因 | 你的风险等位基因拷贝数 |",
        "| --- | --- | --- | --- |",
        *[f"| {rs} | {ea} | {other} | {int(collected.values[f'{rs}_{ea.lower()}_count'])} |"
          for rs, ea, other in ALLELES], "",
        "## 如何理解", "",
        "这个数描述你在指定面板上携带的风险等位基因总量。原研究来自意大利IPF患者，"
        "未为普通人群或中国人群建立个人风险校准，也未给出可用于个人分类的高低风险切点。",
        "它不等同于加权多基因风险评分，也不是生物年龄。不同位点在本计数中权重相同，"
        "不表示它们的生物效应相同；较低计数不能排除IPF。", "",
        "验证状态：暂定。论文公开了全部计分位点和相加规则，但没有公开同一人的逐位点输入与总分配对，"
        "因此尚未复现论文中的个人计分示例。", "",
        "输入按已核实的论文风险等位基因拷贝数读取；不自动转换链方向，不把VCF的ALT拷贝数当成风险拷贝数。",
        "年龄、性别、体检结果和现用药不改变本计数。", "",
        f"边界: {BOUNDARY}", "",
    ]
    (args.out / "report.md").write_text("\n".join(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
