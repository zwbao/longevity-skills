#!/usr/bin/env python3
"""Compare an already computed, study-compatible PRS against main Table 3."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, MODELS, PRS_KEY

TITLE = "祖源特定极端 PRS 阈值对照"


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def with_card(text):
    rows = text.splitlines()
    return "\n".join([rows[0], "", *paper_card_lines(), "", *rows[1:]]) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--ancestry")
    parser.add_argument("--model")
    parser.add_argument("--standardization")
    parser.add_argument("--age")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "problems.json").unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems = list(collected.problems)
    except (OSError, ValueError) as exc:
        collected = skillkit.Collected()
        problems = [problem(PRS_KEY, "file", f"无法读取个人 PRS 表：{exc}。请提供 item,value,unit 格式 CSV。")]

    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
        except ValueError:
            problems.append(problem("age", "parse", "年龄需要是以岁计的有限数值。"))
    if args.age is None or age is not None:
        problems.extend(skillkit.check_scalar(manifest, "age", age))
    ancestry = (args.ancestry or "").upper()
    model = MODELS.get(ancestry)
    if model is None:
        problems.append(problem("ancestry", "missing" if not ancestry else "category",
                                "需要已由遗传分析确定的祖源 AMR、AFR、EAS 或 EUR；不能用国籍、肤色或自报族裔替代。"))
    if not args.model:
        problems.append(problem("model", "missing", "缺少 PRS 的 GWAS、算法和超参数证明，请核查原评分报告后填写模型标识。"))
    elif model and args.model != model["id"]:
        problems.append(problem("model", "model",
                                f"该祖源只接受模型 {model['id']}。请核查已有评分来源，不要把其他模型的 PRS 改名套用。"))
    if args.standardization != "paper-reference":
        problems.append(problem("standardization", "missing" if not args.standardization else "standardization",
                                "需确认分数采用论文同一模型、祖源匹配的 GenoPred 参考标准化口径后，填写 paper-reference。"
                                "原始 PRS、百分位、自行队列标准化、其他参考版本或来源不明分数不能换算；请向原评分提供方核实。"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(with_card(path.read_text()), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {o["key"]: None for o in manifest["outputs"]})
        print(path)
        return skillkit.EXIT_INPUT_PROBLEM

    score = collected.values[PRS_KEY]
    cutoff = model["threshold"]
    reached = score >= cutoff
    membership = "at_or_above" if reached else "below"
    interpretation = ("达到论文所定义的极端 PRS 阈值。这只是研究中的分层标记，并不代表确定患病。"
                      if reached else "未达到论文所定义的极端 PRS 阈值；不能解释为低风险，也不能排除疾病。")
    rows = [f"# {TITLE}", "", "## 个人阈值对照", "",
            f"- 遗传祖源：{model['label']}（{ancestry}）；年龄：{age:g} 岁。",
            f"- 模型：{model['source']}；{model['algorithm']}；{model['parameters']}。",
            f"- 已有参考标准化 PRS：{score:g}；表 3 阈值：{cutoff:g}；判定规则：PRS ≥ 阈值。",
            f"- 结果：{interpretation}", "",
            "## 如何理解", "",
            "这是回顾性病例对照数据内选择的阈值，尚需独立前瞻性人群验证。"
            "病例组还合并了轻度认知障碍（MCI），不能把这个标签直接理解为确诊阿尔茨海默病。",
            "论文中已有对照者达到阈值；队列病例比例不能作为你的个人患病概率。"
            "本报告不根据 APOE、性别或年龄再调整阈值。",
            "分数来源与标准化一致性由原评分报告提供依据；本程序只能检查填写的标识，不能验证基因型或重新生成分数。"
            "论文阈值保留三位小数，贴近阈值的判定受公布精度限制。",
            "", f"边界: {BOUNDARY}"]
    if collected.unmatched:
        rows += ["", "未用于计算的项目：" + "、".join(collected.unmatched)]
    path = args.out / "report.md"
    path.write_text(with_card("\n".join(rows)), encoding="utf-8")
    skillkit.write_result(args.out, manifest, {"prs_z": score, "threshold_z": cutoff,
                                              "threshold_membership": membership})
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
