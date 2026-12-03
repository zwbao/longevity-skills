"""Offline sex-specific calf circumference classification for older adults."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, CUTPOINTS_CM

TITLE = "SNAC-K 小腿围分档"


def calculate(calf_cm, sex):
    cutoff = CUTPOINTS_CM[sex]
    return {
        "calf_cm": calf_cm,
        "cutoff_cm": cutoff,
        "low_calf_category": "below_cutpoint" if calf_cm < cutoff else "not_below_cutpoint",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "problems.json"):
        (args.out / filename).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems = list(collected.problems)
    except (OSError, ValueError) as exc:
        collected = None
        problems = [skillkit.Problem(
            "measurements", "测量表", "file",
            f"无法读取测量表：{exc}。请提供 marker,value,unit 三列的 CSV 或 TSV。",
        )]
    try:
        age = float(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    except ValueError:
        problems.append(skillkit.Problem("age", "实足年龄", "value", "年龄必须是以岁为单位的数字。"))
    sexes = {"male": "male", "m": "male", "男": "male", "男性": "male",
             "female": "female", "f": "female", "女": "female", "女性": "female"}
    sex = sexes.get((args.sex or "").strip().lower())
    if sex is None:
        problems.append(skillkit.Problem(
            "sex", "论文分层性别", "missing" if not args.sex else "value",
            "请提供论文分层性别 male/男 或 female/女，不能自动选择切点。",
        ))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join(card) + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    result = calculate(collected.values["calf_cm"], sex)
    label = ("低于论文切点（研究中的低肌肉量代理分档）"
             if result["low_calf_category"] == "below_cutpoint" else "未低于论文切点")
    lines = card + [
        "## 你的结果", "",
        f"年龄 {age:g} 岁，使用论文{'男性' if sex == 'male' else '女性'}分层。",
        f"小腿围：{result['calf_cm']:.12g} cm；对应切点：< {result['cutoff_cm']:g} cm。",
        f"分档：{label}。", "",
        "判断使用换算后的未舍入数值。等于切点时属于未低于；未低于也不能排除肌肉量或功能问题。",
        "切点来自瑞典斯德哥尔摩 SNAC-K 社区老年队列的性别分层定义。用于其他地区、"
        "住院者或养老机构人群时，适用性尚需核实。",
        "小腿围包含肌肉、脂肪和其他组织；水肿或脂肪增多可能使数值增大，不能将小腿变粗直接解释为肌肉改善。",
        "论文正文没有明确侧别、姿势和重复测量规则；请保留自己的测量部位与方法，比较时使用一致条件。",
        "验证状态：草稿。已核对论文切点，正文及补充材料没有个人小腿围分档算例。",
        "", f"边界: {BOUNDARY}",
    ]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
