"""Offline APOE dosage contrast in the published joint longitudinal-hazard model."""

import argparse
import csv
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (ALLELE_KEY, BOUNDARY, GROUP_ZH, SOURCE_TABLE, TOTAL_BETA)

TITLE = "APOE ε4 联合纵向危险模型"


def calculate(count, ancestry):
    if count not in (0, 1, 2) or ancestry not in TOTAL_BETA:
        raise ValueError("需要已确认的 ε4 整数个数及受支持的祖源组")
    log_hr = TOTAL_BETA[ancestry] * count
    return {"total_hazard_ratio": math.exp(log_hr),
            "log_total_hazard_ratio": log_hr, "reference_group": ancestry}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--ancestry", help="必填：EUR、AFR 或 AMR；不可凭国籍推断")
    parser.add_argument("--age", help="必填年龄（岁），仅检查适用范围，不进入危险比公式")
    parser.add_argument("--sex", help="可选性别，仅作为上下文")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ("result.json", "problems.json", "report.md"):
        (args.out / filename).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "基因检测结果表", "file",
            f"无法读取 CSV 文件，请提供 marker,value,unit 三列：{exc}")])
    problems = list(collected.problems)
    count = collected.values.get(ALLELE_KEY)
    if count is not None and count not in (0, 1, 2):
        problems.append(skillkit.Problem(ALLELE_KEY, "APOE ε4 等位基因个数", "integer",
                                        "请从已确认的 APOE 分型填写 0、1 或 2；不接受插补概率。"))
    ancestry = (args.ancestry or "").upper()
    if ancestry not in TOTAL_BETA:
        problems.append(skillkit.Problem("ancestry", "遗传祖源组", "category",
            "请确认遗传祖源为 EUR、AFR 或 AMR；未知、东亚或不匹配时无法使用本模型，不能按国籍或语言推断。"))
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, "age", age))
        if age is not None and age <= 50:
            problems.append(skillkit.Problem("age", "年龄", "population", "正文排除年龄不超过 50 岁者。"))
    except ValueError:
        problems.append(skillkit.Problem("age", "年龄", "parse", "年龄必须为有限数值，单位为岁。"))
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

    outputs = calculate(count, ancestry)
    skillkit.write_result(args.out, manifest, outputs)
    report = heading + [
        "## 你的结果", "",
        f"使用人群：{GROUP_ZH[ancestry]}（{SOURCE_TABLE[ancestry]}）。",
        f"你提供的 APOE ε4 等位基因个数：{int(count)}。",
        f"相对于同组、协变量相同且 ε4 个数为零者，模型总效应危险比：**{outputs['total_hazard_ratio']:.3f}**。",
        "", "这里的危险比描述随访过程中发病的瞬时危险之比，不是累计概率，也不是一般人群平均风险的倍数。",
        "参考值为 1 不代表没有痴呆风险。两个 ε4 等位基因的结果来自论文线性对数危险假设，"
        "并非论文独立验证的双拷贝风险分组。模型不区分无 ε4 者的 ε2/ε3 分型。",
        "", "年龄用于适用范围检查；年龄、性别及其他协变量在本次比较中保持相同，未计算个人绝对风险。"
        "本研究在基线无轻度认知障碍或痴呆的 HRS 参与者中建模；已患病者不应把此结果作为病程预测。",
        "祖源分组是研究中的遗传分组，不等同于国籍。不能将某组参数移用于东亚或未知祖源。",
    ]
    if ancestry == "AMR":
        report += ["AMR 组总效应未达到统计显著；接近 1 的估计不能证明没有遗传关联。"]
    report += ["", f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
