"""Offline Table 3 lookup with skillkit input validation and Chinese reporting."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, TITLE, evaluate


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age", help="当前年龄（岁），表3覆盖45–75岁")
    parser.add_argument("--sex", help="可选上下文；本查表未按性别分层，不参与计算")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values, problems = collected.values, list(collected.problems)
    except (OSError, ValueError, TypeError) as exc:
        values = {}
        problems = [skillkit.Problem("lifetime_aud", "终生酒精使用障碍史", "file",
                                    f"无法读取病史表：{exc}。请提供item,value,unit表格。")]
    try:
        age = float(args.age) if args.age is not None else None
    except ValueError:
        age = None
        problems.append(skillkit.Problem("age", "年龄", "parse", "年龄须用岁填写为数值。"))
    if not any(p.key == "age" for p in problems):
        problems += skillkit.check_scalar(manifest, "age", age)
    aud = values.get("lifetime_aud")
    if aud is not None and aud not in (0, 1):
        problems.append(skillkit.Problem("lifetime_aud", "终生酒精使用障碍史", "category",
                                        "只接受1（已确认有终生AUD史）或0（已确认无）；未知不能填0，筛查分数不能代填。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {s["key"]: None for s in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM

    result = evaluate(age, aud)
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 查表结果", "",
             f"你提供的年龄：{age:g}岁；终生AUD史：{'已确认有' if aud else '已确认无'}。", ""]
    if result["match_status"] == "no_lifetime_aud":
        lines += ["表3描述有终生AUD史者相对无该病史者的人群差异。你不属于该表的暴露组，因此不输出零岁或任何个人认知老化年数。"]
    else:
        if result["match_status"] == "adjacent":
            lines += ["表3没有该年龄的表值；下面只列相邻两个已发表年龄节点，不插值、不取最近节点，也不把两行视为你的估计区间。", ""]
        else:
            lines += ["你的年龄与表3节点一致。以下为该年龄下有终生AUD史者相对无该病史者的人群模型换算，不是对你的认知测量。", ""]
        lines += ["| 论文年龄节点（岁） | AUD相关认知老化等效年数（年） | 人群估计的95%置信区间（年） |",
                  "| --- | --- | --- |"]
        sides = ("lower",) if result["match_status"] == "exact" else ("lower", "upper")
        for side in sides:
            lines.append(f"| {result[f'reference_age_{side}']:g} | {result[f'equivalent_years_at_{side}_age']:.1f} | "
                         f"[{result[f'ci_lower_at_{side}_age']:.1f}, {result[f'ci_upper_at_{side}_age']:.1f}] |")
        lines += ["", "区间反映模型估计的不确定性，不是个人预测区间。负下限不能解释为饮酒有保护作用；印出下限为0.0也不能据此重新判定显著性。"]
    lines += ["", "## 如何理解", "",
              "终生AUD史指研究访谈中最重饮酒时期符合至少两项DSM-5相关标准的病史；当前不喝酒不等于没有终生AUD史。当前每周饮酒量、AUDIT-C分数不能代替这个输入，也不能由本工具自行确诊。",
              "研究使用COGA家系样本的长期饮酒史和不同年龄的认知测评；该模型没有给出你的连续认知测量轨迹，且尚无独立人群验证。这里只使用总认知综合分对应的表3，不能推算流体或晶体认知的等效年龄。",
              "年龄和已发生的终生病史不是本模型可调整的目标；查表不能估算减少饮酒或治疗后能恢复多少年。", "",
              f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
