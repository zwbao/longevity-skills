"""Four-meter walk and clinician-assessed cognition: offline cohort grouping."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (
    BOUNDARY, COGNITION_LABELS, COGNITION_VALUES, COHORT_AGE_RANGE,
    COHORT_ASSOCIATIONS, CUTOFFS, DISTANCE_M, GROUP_LABELS, SEX_VALUES,
)

TITLE = "四米步行与认知状态：90 岁以上者的研究分组"


def classify(speed_m_s, sex, cognition):
    slow = speed_m_s < CUTOFFS[sex]
    impaired = cognition in ("cind", "dementia")
    if slow and impaired:
        return "both"
    if slow:
        return "slow_gait"
    return "impaired_cognition" if impaired else "none"


def cohort_association(sex, group):
    return COHORT_ASSOCIATIONS[sex][group]


def calculate(time_s, sex, cognition):
    speed = DISTANCE_M / time_s
    group = classify(speed, sex, cognition)
    irr, low, high = cohort_association(sex, group)
    return {
        "gait_speed_m_s": speed,
        "gait_cutoff_m_s": CUTOFFS[sex],
        "gait_cognition_group": group,
        "cohort_irr": irr,
        "cohort_irr_ci_low": low,
        "cohort_irr_ci_high": high,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--cognition", help="已有专业评估：none / cind / dementia")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "problems.json", "report.md"):
        (args.out / filename).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems = list(collected.problems)
    except (OSError, ValueError) as exc:
        collected = None
        problems = [skillkit.Problem("walk_4m_time_s", "四米步行时间", "file",
                                    f"无法读取测量表：{exc}。请提供 item,value,unit 三列 CSV 或 TSV。")]
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    except ValueError:
        problems.append(skillkit.Problem("age", "实足年龄", "value", "年龄必须是以岁为单位的有限数值。"))
    sex = SEX_VALUES.get((args.sex or "").strip().lower())
    cognition = COGNITION_VALUES.get((args.cognition or "").strip().lower())
    if sex is None:
        problems.append(skillkit.Problem("sex", "论文分层性别", "missing" if not args.sex else "value",
                                        "请提供论文分层性别 male/男 或 female/女，不能代选切点。"))
    if cognition is None:
        problems.append(skillkit.Problem("cognition", "已有认知诊断", "missing" if not args.cognition else "value",
                                        "需要专业评估给出的无认知损害（none）、认知损害无痴呆（cind）或痴呆（dementia）。"
                                        "没有评估不能填 none；主观健忘、单个量表分数或 MCI 标签不能自动替代论文的 CIND。"))
    card = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join(card) + body, encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    time_s = collected.values["walk_4m_time_s"]
    result = calculate(time_s, sex, cognition)
    group = result["gait_cognition_group"]
    irr, low, high = cohort_association(sex, group)
    lines = card + [
        "## 你的分组", "",
        f"年龄 {age:g} 岁；按论文{'男性' if sex == 'male' else '女性'}分层。",
        f"四米计时 {time_s:g} 秒，步速为 {DISTANCE_M} ÷ {time_s:g} = {result['gait_speed_m_s']:.6g} 米/秒。",
        f"该性别的队列切点为 {CUTOFFS[sex]:g} 米/秒；只有严格低于才归入慢步速，等于切点不算慢步速。",
        f"已有认知诊断：{COGNITION_LABELS[cognition]}。研究将 CIND 与痴呆合并为认知损害。",
        f"你的研究分组：**{GROUP_LABELS[group]}**。", "",
        "判断使用未显示舍入的步速；显示值接近切点时应保留原始计时精度。",
        "## 对应的群体研究结果", "",
    ]
    if group == "none":
        lines += ["你对应表 2 的参照组，发生率比按定义为 1.0，论文未为参照值报告置信区间。",
                  "参照组不等于没有跌倒风险。"]
    else:
        lines += [f"表 2 人口学调整模型中，同性别该组相对参照组的跌倒发生率比为 {irr:.2f}，"
                  f"95% 置信区间 {low:.2f}–{high:.2f}。这是群体随访关联，不是你的个人预测。"]
        if low <= 1 <= high:
            lines += ["该区间跨过 1，研究未显示这一组有明确的发生率升高；这不表示个人没有风险。"]
    lines += [
        "人口学调整模型纳入年龄、教育、研究随访时间及性别相关项；本工具只查表，不重新拟合或计算个人调整后概率。",
        "## 测量与适用范围", "",
        "需使用同次评估的四米步行计时与专业认知诊断。步行按平常速度，计时区前留 0.6 米加速、"
        "后留 1.5 米减速；第一只脚跨过起点开始计时，第一只脚跨过终点结束。"
        "使用手杖或助行器需记录，不要求为了测量移除。",
        "无法完成测试者不应填零或估计秒数；本工具使用完成四米测试者的主分析，不代套未完成测试者的敏感性分析。",
        "本研究来自美国 The 90+ Study，以白人、社区居住者为主；未做中国人群外部验证。"
        "助行器、既往跌倒和其他健康情况仍需完整评估，本分组不涵盖全部危险因素。",
    ]
    if age > COHORT_AGE_RANGE[1]:
        lines += [f"你的年龄超出主分析观察上限 {COHORT_AGE_RANGE[1]:g} 岁，当前分组属于年龄范围外推。"]
    if collected.unmatched:
        lines += ["测量表中未使用的项目：" + "、".join(collected.unmatched) + "。"]
    lines += ["", "验证状态：仍在验证（draft）。已核对印出的切点和表 2 数值；论文未提供个人四米计时到分组的算例。",
              "", f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
