"""Offline calibration from already measured net walking PAEE."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ABSOLUTE_THRESHOLD, COHORT_WALK_MEAN, BOUNDARY

TITLE = "惯常步行校准的相对活动强度阈值"


def calculate(walk_paee):
    return {
        "relative_threshold_j_kg_min": walk_paee * ABSOLUTE_THRESHOLD / COHORT_WALK_MEAN,
        "absolute_threshold_j_kg_min": ABSOLUTE_THRESHOLD,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex", help="可选个人背景；不参与计算，不改变阈值")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems = list(collected.problems)
    except (OSError, ValueError) as exc:
        collected = None
        problems = [skillkit.Problem("measurements", "测量表", "file",
                    f"无法读取测量表：{exc}。请提供 marker,value,unit 三列的 CSV 或 TSV。")]
    try:
        age = float(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    except ValueError:
        problems.append(skillkit.Problem("age", "测量时年龄", "value", "年龄必须是以岁为单位的数字。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join(card) + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    walk = collected.values["walk_paee_j_kg_min"]
    result = calculate(walk)
    lines = card + [
        "## 你的结果", "",
        f"测量时年龄：{age:g} 岁；惯常步行净活动能耗率：{walk:g} J/kg/min。",
        "", "| 指标 | 数值 |", "|---|---:|",
        f"| 你的相对 MVPA 阈值 | {result['relative_threshold_j_kg_min']:.6g} J/kg/min |",
        f"| 研究的固定绝对 MVPA 阈值 | {ABSOLUTE_THRESHOLD:g} J/kg/min |", "",
        "这是中高强度体力活动（MVPA）的研究分类阈值。它描述相对于惯常步行能力的活动强度，"
        "不是你应达到的运动目标，也不能说明哪种运动对你安全。阈值更高不代表应当追求更高强度。",
        "输入须来自室内走廊、按自己惯常速度进行的改良六分钟步行测试，且为同研究口径的净活动能耗率（PAEE）。"
        "它不包含基础代谢，不能用总能耗、步行距离、步数、心率、MET、手表活动热量或每日总热量直接替代。"
        "本工具不从原始传感器信号估计 PAEE，也不估计连续活动时长或全天 MVPA 能耗。",
        "研究来自芬兰社区老年人，基线为 75、80、85 岁三组；本工具以 75–85 岁作为使用范围，"
        "中间年龄并非独立验证人群。其他地区、健康状况及设备算法的适用性尚未建立。",
        "验证状态：草稿。已核对正文阈值公式及均值校准关系，但没有可复现的个人阈值算例。"
        "补充图中的功能变化预测是队列模型结果，不作为你的预测。",
        "", f"边界: {BOUNDARY}",
    ]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
