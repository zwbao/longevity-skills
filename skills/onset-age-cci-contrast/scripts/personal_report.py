"""Single-phenotype, fixed-age onset contrast; standard-library runtime."""
import argparse
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COEFFICIENTS

TITLE = "首次诊断年龄与共病负担模型对照"


def contrast(phecode, age, onset, reference):
    """Difference in age-adjusted CCI predictions, not absolute CCI."""
    terms = COEFFICIENTS[phecode]
    return (terms["coefficient_onset"] + age * terms["coefficient_age_onset"]) * (onset - reference)


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--phecode")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    # A failed rerun must not leave a previous successful result visible.
    for name in ("result.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    problems = []
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems.extend(collected.problems)
        values = collected.values
        if collected.unmatched:
            problems.append(skillkit.Problem("measurements", "病史表", "unknown",
                                             "有无法识别的指标，请核对：" + "、".join(collected.unmatched)))
    except (OSError, ValueError, UnicodeError) as exc:
        values = {}
        problems.append(skillkit.Problem("measurements", "病史表", "invalid", f"无法读取病史表：{exc}"))
    age = None
    if args.age is not None:
        try:
            age = float(args.age)
            if not math.isfinite(age):
                raise ValueError
        except ValueError:
            problems.append(skillkit.Problem("age", "当前年龄", "invalid", "当前年龄须为有限数值，单位为岁。"))
            age = None
    problems.extend(skillkit.check_scalar(manifest, "age", age))
    if args.phecode not in COEFFICIENTS:
        problems.append(skillkit.Problem("phecode", "表型编码", "missing" if args.phecode is None else "invalid",
                                         "请提供补表2支持的phecode，例如原发性高血压为401.1；不要直接填ICD编码或猜测映射。支持清单见data/table2.tsv。"))
    if args.sex is not None and args.sex not in ("female", "male", "unknown"):
        problems.append(skillkit.Problem("sex", "性别", "invalid", "性别可省略；若填写请用female、male或unknown。性别项在本对照中抵消。"))
    for key in ("onset_age_years", "reference_onset_age_years"):
        if key in values and (not math.isfinite(values[key]) or values[key] <= 0 or
                              (age is not None and values[key] > age)):
            problems.append(skillkit.Problem(key, key, "range",
                                             "首次记录年龄与参照年龄均须大于0且不超过当前年龄；缺失或未患该病不能填0。"))
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        content = report.read_text(encoding="utf-8").split("\n", 1)[1]
        report.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", content]), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    onset, reference = values["onset_age_years"], values["reference_onset_age_years"]
    difference = contrast(args.phecode, age, onset, reference)
    terms = COEFFICIENTS[args.phecode]
    direction = "高于" if difference > 0 else "低于" if difference < 0 else "等于"
    label = "（原发性高血压）" if args.phecode == "401.1" else ""
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 你的模型对照", "",
             f"表型：phecode {args.phecode}{label}。",
             f"当前年龄：{age:g}岁；首次记录年龄：{onset:g}岁；参照首次记录年龄：{reference:g}岁。",
             f"年龄校正 CCI 预测差值：**{difference:+.6f}分**（本人首次记录年龄对应值减参照值）。",
             f"在该关联模型中，本人的首次记录年龄对应的预测值{direction}参照值。",
             "参照年龄由你提供，不是健康标准、同龄人均值或临床切点。", "",
             "## 怎样理解", "",
             "差值保留了当前年龄与首次记录年龄的交互作用，因此不能仅凭首次记录年龄系数的负号判断方向。",
             "这只是研究人群中单个表型的数学对照；不同疾病分别拟合，不能合并成个人总分。",
             "记录更早不等于疾病真正发生得更早；人群关联未验证为你的未来结局预测。",
             "尚未复现论文印出的个人示例（Tier A draft）。输入范围仅用于排查填错，不是模型适用年龄的验证。", "",
             "## 计算依据", "",
             "ΔCCI = (首次记录年龄系数 + 当前年龄 × 交互项系数) × (首次记录年龄 − 参照首次记录年龄)。",
             f"补表2：首次记录年龄系数 {terms['coefficient_onset']:.8g}；交互项系数 {terms['coefficient_age_onset']:.8g}。",
             "固定当前年龄和性别后，截距、年龄主效应和性别项抵消；没有估算未公开的截距。", "",
             f"边界: {BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, {"phecode": args.phecode, "cci_contrast": difference})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
