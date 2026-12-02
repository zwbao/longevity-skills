"""Offline lookup of printed cohort predictions, using validated personal inputs."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COHORTS, INPUT_KEY, TITLE, lookup, points


def problem(key, label, message, kind="unsupported"):
    return skillkit.Problem(key, label, kind, message)


def collect(path, manifest, cohort, label):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError) as exc:
        return None, [problem(INPUT_KEY, label, f"{label}文件无法读取：{exc}", "file")]
    problems = list(data.problems)
    if data.unmatched:
        problems.append(problem(INPUT_KEY, label, f"{label}含无法识别的项目：{'、'.join(data.unmatched)}。只接受血浆 NfL，不将血清或脑脊液结果换算为血浆结果。"))
    value = data.values.get(INPUT_KEY)
    if value is not None and cohort in COHORTS and value not in points(cohort):
        available = '、'.join(f"{p:g}" for p in points(cohort))
        problems.append(problem(INPUT_KEY, label, f"{label}为 {value:g} pg/mL。所选队列只印出 {available} pg/mL；未印出该浓度的预测值，不能插值、取整或外推，请保留真实测量。"))
    if label == "目标浓度":
        for p in problems:
            p.message_zh = "目标文件：" + p.message_zh
    return value, problems


def scalar(manifest, key, raw):
    try:
        value = None if raw is None else skillkit.parse_number(raw)
        return value, skillkit.check_scalar(manifest, key, value)
    except ValueError:
        return None, [problem(key, key, f"{key} 必须是有限数值。", "parse")]


def differences(current, other):
    return {key: round(other[key] - current[key], 10)
            for key in ("rmst_years", "survival_percent")}


def levers(current, target=None):
    cohort, nfl, horizon = current["cohort"], current[INPUT_KEY], current["horizon_years"]
    values = points(cohort)
    index = values.index(nfl)
    adjacent = [values[i] for i in (index - 1, index + 1) if 0 <= i < len(values)]
    result = {
        "schema": "longevity-levers/1", "model": "nfl-oldest-old-survival-lookup",
        "current": current,
        "sensitivity": [{"key": INPUT_KEY, "unit": "pg/mL", "value": nfl,
                         "method": "adjacent_printed_points",
                         "neighbors": [{INPUT_KEY: p, "outputs": lookup(cohort, p, horizon),
                                        "delta": differences(current, lookup(cohort, p, horizon))}
                                       for p in adjacent]}],
        "levers": [],
        "note_zh": "仅比较相邻印出点或用户指定点；浓度间隔不相等，没有连续导数。差值来自四舍五入后的表值，生存概率差的单位为百分点，RMST差为年。不计算差值置信区间，不表示NfL可主动调节或降低NfL会延寿。",
    }
    if target is not None:
        other = lookup(cohort, target, horizon)
        delta = differences(current, other)
        result["targets"] = {"values": {INPUT_KEY: target}, "outputs": other, "delta": delta}
        result["levers"] = [{"key": INPUT_KEY, "label_zh": "血浆NfL浓度情景", "unit": "pg/mL",
                             "from": nfl, "to": target, "outputs": other, "delta": delta}]
    return result


def table(row):
    return ["| 研究模型查表项 | 表中估计 | 研究模型的95%置信区间 |", "|---|---:|---|",
            f"| 存活至该窗口末的概率 | {row['survival_percent']:.1f}% | {row['survival_ci_lower_percent']:.1f}%–{row['survival_ci_upper_percent']:.1f}% |",
            f"| 窗口内限制平均生存时间（RMST） | {row['rmst_years']:.2f} 年 | {row['rmst_ci_lower_years']:.2f}–{row['rmst_ci_upper_years']:.2f} 年 |",
            f"| 相对本队列NfL中位数的RMST差 | {row['rmst_difference_months']:+.1f} 个月 | 原表未列差值区间 |"]


def render(current, age, sex, target):
    cohort = COHORTS[current["cohort"]]
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 查表结果", "",
             f"你提供的血浆 NfL：{current[INPUT_KEY]:g} pg/mL；年龄：{age:g} 岁。",
             f"所选参照：{cohort['label']}；从采血起 {current['horizon_years']:g} 年窗口。", "",
             "以下估计固定年龄、性别及日常活动能力为该队列均值；年龄仅用于范围检查，性别不改变表值。所选队列是研究参照，并不表示你属于该研究人群。", "",
             *table(current), "",
             f"参照浓度为该队列中位数 {current['reference_nfl_pg_ml']:g} pg/mL。差值直接抄自原表，未用已四舍五入的RMST重新相减。",
             "RMST是指定窗口内生存时间的研究模型均值，不能理解为还剩多少年。置信区间反映研究估计的不确定性，不是个人寿命区间。0.0%也是表格舍入值，不代表事件绝无可能。", "",
             "研究来自荷兰及丹麦高龄队列；荷兰队列在入组时自报认知健康，丹麦队列为人群队列。血浆NfL以Simoa测定：荷兰使用N4PE试剂，丹麦使用NF-Light Advantage试剂。其他检测平台、血清及脑脊液结果不能直接套用。",
             "年龄、性别、认知或日常活动能力没有被用于个体化校准；肾功能、炎症等未消除的混杂因素可能影响NfL。预印本，未经同行评审。"]
    if sex is not None:
        lines += [f"性别背景：{'男' if sex == 'male' else '女'}；查表仍使用研究队列均值。"]
    if target is not None:
        lines += ["", "## 用户指定的浓度情景", "", f"情景浓度：{target:g} pg/mL，队列和时间窗口相同。",
                  *table(lookup(current['cohort'], target, current['horizon_years'])), "",
                  "这是两个印出点的比较，不是建议达到某个NfL水平，也不说明改变NfL能改变生存。"]
    return "\n".join(lines + ["", f"边界: {BOUNDARY}", ""])


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--cohort", help="dutch_centenarians/danish_centenarians/danish_nonagenarians")
    parser.add_argument("--horizon", help="百岁队列1/2/3年；九十多岁队列2/4/6年")
    parser.add_argument("--age")
    parser.add_argument("--sex", help="可选male/female，不用于个体化调整")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("problems.json", "result.json", "levers.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    age, problems = scalar(manifest, "age", args.age)
    horizon, horizon_problems = scalar(manifest, "horizon_years", args.horizon)
    problems += horizon_problems
    if args.cohort not in COHORTS:
        problems.append(problem("cohort", "参照队列", "请选择参照队列：dutch_centenarians（荷兰认知健康百岁）、danish_centenarians（丹麦百岁）、danish_nonagenarians（丹麦九十多岁）。不按国籍自动选择。"))
    else:
        if horizon is not None and horizon not in COHORTS[args.cohort]["horizons"]:
            problems.append(problem("horizon_years", "时间窗口", "该队列没有此时间窗口的印出值。"))
        if age is not None and ((args.cohort == "danish_nonagenarians" and age >= 100)
                                or (args.cohort != "danish_nonagenarians" and age < 100)):
            problems.append(problem("age", "年龄", "年龄与所选百岁/九十多岁参照队列不符；不自动换队列。"))
    if args.sex is not None and args.sex not in ("male", "female"):
        problems.append(problem("sex", "性别", "性别参数只接受male或female，也可省略。"))
    nfl, measurement_problems = collect(args.measurements, manifest, args.cohort, "血浆NfL")
    problems += measurement_problems
    target = None
    if args.targets is not None:
        target, target_problems = collect(args.targets, manifest, args.cohort, "目标浓度")
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text().split("\n", 1)[1]
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        skillkit.write_result(args.out, manifest, {s["key"]: None for s in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM
    current = lookup(args.cohort, nfl, horizon)
    skillkit.write_result(args.out, manifest, current)
    (args.out / "report.md").write_text(render(current, age, args.sex, target), encoding="utf-8")
    (args.out / "levers.json").write_text(json.dumps(levers(current, target), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
