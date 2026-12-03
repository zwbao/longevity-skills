"""Compare an already-computed, study-matched PRS with Table 3 thresholds."""
from __future__ import annotations

import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (APOE_DIPLOTYPES, BOUNDARY, CONFIGS, MIN_STUDY_AGE,
                     PRS_KEY, STANDARDIZATION)


def classify(ancestry: str, prs_z: float) -> dict:
    cutoff = CONFIGS[ancestry]["cutoff"]
    return {
        "prs_z": prs_z,
        "threshold_z": cutoff,
        "threshold_category": ("at_or_above_printed_threshold" if prs_z >= cutoff
                               else "below_printed_threshold"),
    }


def problem(key, label, message, kind="configuration"):
    return skillkit.Problem(key, label, kind, message)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--ancestry", help="Genetically inferred AMR / AFR / EAS / EUR")
    parser.add_argument("--score-config", help="Exact Table 3 configuration identifier")
    parser.add_argument("--standardization", help="study-matched only after provenance verification")
    parser.add_argument("--age")
    parser.add_argument("--sex", help="Optional male/female/男/女/M/F; context only")
    parser.add_argument("--apoe", help="Optional e22/e23/e24/e33/e34/e44; context only")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    problems = []
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems.extend(collected.problems)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        collected = skillkit.Collected()
        problems.append(problem("measurements", "测量表", f"无法读取测量表：{exc}", "file"))
    if collected.unmatched:
        problems.append(problem(PRS_KEY, "PRS 名称", "存在未识别的项目：" + "、".join(collected.unmatched)
                                + "。请使用 prs_z 或清单内的别名，不可混入其他评分。", "name"))
    ancestry = (args.ancestry or "").upper()
    if ancestry not in CONFIGS:
        problems.append(problem("ancestry", "遗传祖源", "缺少或无法识别遗传祖源；只接受 AMR、AFR、EAS、EUR，不可用国籍或自报族群代替。"))
    elif args.score_config != CONFIGS[ancestry]["id"]:
        problems.append(problem("score_config", "评分配置", "此祖源需要评分配置 " + CONFIGS[ancestry]["id"]
                                + "；请先核对本人评分的模型来源，不能只改标签。"))
    if args.standardization != STANDARDIZATION:
        problems.append(problem("standardization", "标准化来源", "需确认本人 PRS 与论文使用相同的 GenoPred 评分及参考标准化配置，"
                                "再传 --standardization study-matched；普通 z 分数、百分位或未知配置不能替代。"))
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    except ValueError:
        problems.append(problem("age", "年龄", "年龄应为有限的年数。", "parse"))
    sex = None
    if args.sex is not None:
        sex = {"male": "男", "m": "男", "男": "男", "female": "女", "f": "女", "女": "女"}.get(args.sex.lower())
        if sex is None:
            problems.append(problem("sex", "性别", "性别只接受 male/female/男/女/M/F，或省略；不参与阈值计算。"))
    apoe = args.apoe.lower() if args.apoe is not None else None
    if apoe is not None and apoe not in APOE_DIPLOTYPES:
        problems.append(problem("apoe", "APOE 双倍型", "APOE 只接受 e22、e23、e24、e33、e34、e44，或省略；不推断未知分型。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, "极端 PRS 阈值判读", BOUNDARY)
        path.write_text("\n".join(paper_card_lines()) + "\n\n" + path.read_text()
                        .replace("边界: ", "边界："), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM
    result = classify(ancestry, collected.values[PRS_KEY])
    result.update({"genetic_ancestry": ancestry, "score_configuration": args.score_config,
                   "apoe_diplotype": apoe,
                   "age_applicability": "below_study_age" if age < MIN_STUDY_AGE else "meets_study_minimum_age"})
    skillkit.write_result(args.out, manifest, result)
    config = CONFIGS[ancestry]
    lines = paper_card_lines() + ["", "# 你的极端 PRS 阈值判读", "",
        f"遗传祖源：{config['label']}（{ancestry}）。年龄：{age:g} 岁。",
        f"评分配置：{config['description']}。",
        "来源声明：已由输入方核对为论文同配置、同参考标准化尺度；本脚本不从基因型重建或验证上游评分。",
        f"你的标准化 PRS：{result['prs_z']:g}；论文切点：{result['threshold_z']:g}。"]
    if result["threshold_category"] == "at_or_above_printed_threshold":
        lines += ["判读：达到或超过论文印出的极端 PRS 切点。这仅表示命中研究阈值。"]
    else:
        lines += ["判读：低于论文印出的极端 PRS 切点。未命中不代表低风险，也不能排除疾病。"]
    lines += ["采用包含等号的比较；切点按论文印刷精度保留，接近切点时不追加未经发表的小数。",
              f"APOE 双倍型：{apoe or '未提供'}。仅作为背景记录，不改变切点，不进行 JRip 联合分层。"]
    if sex:
        lines += [f"性别：{sex}（背景记录）。"]
    if age < MIN_STUDY_AGE:
        lines += [f"适用性：你的年龄低于研究纳入年龄（{MIN_STUDY_AGE} 岁）；此处仅作数值比较，不外推研究的病例富集结果。"]
    lines += ["研究在同一病例对照数据中选取阈值，病例含 MCI；病例比例受抽样影响，不能作为你的将来发病概率。",
              "遗传评分不是可调节的生活方式目标，本方法不产生目标模拟或用药建议。", "", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
