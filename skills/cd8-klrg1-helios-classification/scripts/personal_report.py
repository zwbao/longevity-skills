"""Offline classification of complete, laboratory-gated CD8 joint counts."""
import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, GATES, INPUT_KEYS, PATTERNS, gate_label

TITLE = "CD8+ T 细胞 KLRG1–Helios 联合表型分群"


def classify(pattern):
    if pattern not in PATTERNS:
        raise ValueError("Expected four n/p calls in CD45RA, CD28, KLRG1, Helios order")
    for population, gate in GATES.items():
        if all(wanted is None or actual == wanted for actual, wanted in zip(pattern, gate)):
            return population
    return "unclassified"


def calculate(values):
    counts = {g: 0 for g in GATES}
    counts["unclassified"] = 0
    for pattern, key in zip(PATTERNS, INPUT_KEYS):
        counts[classify(pattern)] += int(values[key])
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("全部 CD8+ 细胞计数必须大于零。")
    outputs = {"total_cd8_count": total}
    for group, count in counts.items():
        prefix = "unclassified" if group == "unclassified" else f"population_{group.lower()}"
        outputs[f"{prefix}_count"] = count
        outputs[f"{prefix}_percent"] = count / total * 100
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path, help="完整的四标志物联合表型事件计数 CSV")
    parser.add_argument("--age", help="可选年龄，岁；不改变分群")
    parser.add_argument("--sex", help="可选男/女/其他/未知；不改变分群")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error, AttributeError, UnicodeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            "measurements", "联合表型计数表", "file", f"无法读取 CSV：{exc}")])
    problems = list(collected.problems)
    if collected.unmatched:
        problems.append(skillkit.Problem("measurements", "联合表型计数表", "unknown",
            "存在未识别的项目，请核对四标志物的联合表型名称：" + "、".join(collected.unmatched)))
    for key in INPUT_KEYS:
        if key in collected.values and not collected.values[key].is_integer():
            problems.append(skillkit.Problem(key, skillkit.spec_by_key(manifest, key)["label_zh"],
                "integer", "请提供整数细胞事件数，不能填写百分比、荧光强度或细胞浓度。"))
    if not problems and sum(collected.values[k] for k in INPUT_KEYS) <= 0:
        problems.append(skillkit.Problem("measurements", "联合表型计数表", "empty",
            "全部 CD8+ 细胞计数必须大于零，请提供有效样本。"))
    if args.age is not None:
        try:
            problems.extend(skillkit.check_scalar(manifest, "age", skillkit.parse_number(args.age)))
        except ValueError:
            problems.append(skillkit.Problem("age", "年龄", "parse", "年龄须为有限数值，单位岁。"))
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

    outputs = calculate(collected.values)
    skillkit.write_result(args.out, manifest, outputs)
    report = heading + [
        "## 你的结果", "",
        "验证状态：暂定。分群定义已核对；尚未复现论文中完整的个人输入与亚群比例实例。", "",
        f"本次纳入的 CD8+ 细胞事件总数：**{outputs['total_cd8_count']}**。",
        "分母为本次样本全部已完成四标志物判定的 CD8+ 细胞，包括未分类细胞。", "",
        "| 亚群 | 表型（± 表示该分支不使用此标志物） | 事件数 | 占全部 CD8+ 细胞 |",
        "| --- | --- | ---: | ---: |",
    ]
    for group, gate in GATES.items():
        prefix = f"population_{group.lower()}"
        report.append(f"| {group} | {gate_label(gate)} | {outputs[prefix + '_count']} | {outputs[prefix + '_percent']:.4f}% |")
    report += [
        f"| 未分类 | CD45RA− CD28− KLRG1± Helios+ | {outputs['unclassified_count']} | {outputs['unclassified_percent']:.4f}% |",
        "", "## 如何理解", "",
        "这些结果描述细胞组成，没有个人正常范围或高低风险切点。"
        "论文中的群体功能差异不能当作这份样本实际测得的功能。",
        "未分类表示不满足论文九类定义，不表示异常；不将其并入 G，也不把九类重新归一化到全部。",
        "本次输入须来自同一时间、同一样本、同一套实验室门控。"
        "四项各自的阳性率、常规 CD8 比例、原始荧光强度及缺测值不能替代联合表型计数。"
        "Helios 为胞内标志物，需要相应检测。",
        "年龄、性别不改变分类；本方法不能从细胞比例反推 CMV 感染状态。",
        "定义采用正文及图 1、图 5；补图 3a 的部分 CD28 分支标签与这些定义冲突，"
        "详细核对记录见 references/contract.md。", "",
        f"边界: {BOUNDARY}", "",
    ]
    (args.out / "report.md").write_text("\n".join(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
