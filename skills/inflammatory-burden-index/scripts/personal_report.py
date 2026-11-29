"""Local IBI calculation, with explicit units and an exploratory threshold."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BIOMARKERS, BOUNDARY, DERIVATION_MIN_AGE, IBI_THRESHOLD, SCENARIO_NOTE, THRESHOLD_NOTE, TITLE


def stratum(ibi: float) -> str:
    return "high" if ibi >= IBI_THRESHOLD else "low"


def calculate(values: dict) -> dict:
    nlr = values["neutrophils_10e9_l"] / values["lymphocytes_10e9_l"]
    ibi = values["crp_mg_l"] * nlr
    return {"nlr": nlr, "ibi_mg_l": ibi, "ibi_stratum": stratum(ibi)}


def levers(values: dict, targets: dict) -> dict:
    current = calculate(values)
    c, n, l = (values[key] for key, _, _ in BIOMARKERS)
    slopes = [n / l, c / l, -c * n / l**2]
    payload = {
        "schema": "longevity-levers/1", "model": "inflammatory_burden_index",
        "model_zh": "炎症负担指数（探索性）", "current": current,
        "sensitivity": [
            {"key": key, "label_zh": label, "unit": unit, "value": values[key], "ibi_per_unit": slope}
            for (key, label, unit), slope in zip(BIOMARKERS, slopes)
        ], "levers": [], "note_zh": SCENARIO_NOTE,
    }
    for key, label, unit in BIOMARKERS:
        if key in targets:
            changed = calculate({**values, key: targets[key]})
            payload["levers"].append({"key": key, "label_zh": label, "unit": unit,
                "from": values[key], "to": targets[key], **changed,
                "ibi_delta": changed["ibi_mg_l"] - current["ibi_mg_l"]})
    if targets:
        together = calculate({**values, **targets})
        payload["targets"] = {"values": targets, **together,
            "ibi_delta": together["ibi_mg_l"] - current["ibi_mg_l"]}
    return payload


def collect(path, manifest, partial=False):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError, csv.Error, AttributeError) as exc:
        return skillkit.Collected(problems=[skillkit.Problem("file", "测量文件", "format",
            f"无法读取文件 {path}：{exc}。请提供 marker,value,unit 表头的 UTF-8 CSV。")])
    if partial:
        data.problems = [p for p in data.problems if p.kind != "missing"]
        for name in data.unmatched:
            data.problems.append(skillkit.Problem("targets", "目标值", "unknown", f"目标文件项目未识别：{name}。"))
        if not data.values and not data.problems:
            data.problems.append(skillkit.Problem("targets", "目标值", "missing", "目标文件没有可用的目标值。"))
        for p in data.problems:
            p.message_zh = "目标文件：" + p.message_zh
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--biomarkers", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--age", help="可选实足年龄，岁；只用于说明研究人群范围")
    parser.add_argument("--sex", help="可选：男、女、male、female、other、unknown；不参与公式")
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "problems.json", "levers.json", "report.md"):
        (args.out / name).unlink(missing_ok=True)
    data = collect(args.biomarkers, manifest)
    problems = list(data.problems)
    age = None
    if args.age is not None:
        try:
            age_problems = skillkit.check_scalar(manifest, "age", args.age)
        except ValueError:
            age_problems = [skillkit.Problem("age", "实足年龄", "format", "实足年龄应填写数字，单位为岁。")]
        problems.extend(age_problems)
        if not age_problems:
            age = float(args.age)
    sex_values = {"男", "女", "其他", "未知", "male", "female", "other", "unknown"}
    if args.sex is not None and args.sex.casefold() not in sex_values:
        problems.append(skillkit.Problem("sex", "性别", "format", "性别请填写男、女、其他、未知或 male、female、other、unknown。"))
    targets = collect(args.targets, manifest, partial=True) if args.targets is not None else skillkit.Collected()
    problems.extend(targets.problems)
    if data.values.get("lymphocytes_10e9_l") == 0:
        problems.append(skillkit.Problem("lymphocytes_10e9_l", "淋巴细胞计数", "range", "淋巴细胞计数必须大于零，不能用零作分母。"))
    if targets.values.get("lymphocytes_10e9_l") == 0:
        problems.append(skillkit.Problem("lymphocytes_10e9_l", "淋巴细胞计数", "range", "目标文件：淋巴细胞计数必须大于零，不能用零作分母。"))
    header = [f"# {TITLE}", "", *paper_card_lines(), ""]
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        error_body = path.read_text(encoding="utf-8").split("\n", 1)[1]
        path.write_text("\n".join(header) + error_body, encoding="utf-8")
        skillkit.write_result(args.out, manifest, {spec["key"]: None for spec in manifest["outputs"]})
        return skillkit.EXIT_INPUT_PROBLEM
    values = calculate(data.values)
    scenario = levers(data.values, targets.values)
    skillkit.write_result(args.out, manifest, values)
    (args.out / "levers.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    group = "较高组" if values["ibi_stratum"] == "high" else "较低组"
    lines = header + ["## 你的结果", "",
        f"- 中性粒细胞与淋巴细胞比值（NLR）：{values['nlr']:.6g}。",
        f"- 炎症负担指数（IBI）：{values['ibi_mg_l']:.6g} mg/L。",
        f"- 按论文印刷定义复述的分组：{group}（低于 {IBI_THRESHOLD} 为较低组，达到或超过为较高组；未验证）。",
        "", "这里的高低是研究分组，不是临床正常范围，也不表示已经或尚未发生加速衰老。", "",
        THRESHOLD_NOTE, "",
        "验证状态：尚未复现论文完整个人示例；论文未提供同一个人的三项输入及对应 IBI 输出。",
        "", "## 使用的测量", "", "| 项目 | 换算后的值 | 单位 |", "|---|---:|---|"]
    lines += [f"| {label} | {data.values[key]:.6g} | {unit} |" for key, label, unit in BIOMARKERS]
    lines += ["", "计算采用同一次采血的 CRP 和两种细胞的绝对计数；不混用百分比。分组使用未四舍五入的数值。"]
    if data.unmatched:
        lines += ["", "未用于本次计算的化验项目：" + "、".join(data.unmatched) + "。"]
    if age is not None:
        lines += ["", f"实足年龄：{age:g} 岁；性别：{args.sex or '未提供'}。年龄和性别不进入 IBI 公式。"]
    lines += ["", f"研究的甲基化分析来自美国 {DERIVATION_MIN_AGE} 岁及以上成人；其他年龄或人群的分层适用性尚未确认。"]
    if age is not None and age < DERIVATION_MIN_AGE:
        lines += ["你的年龄低于该研究人群的年龄下限，以上分层仅为公式演示。"]
    if targets.values:
        target = scenario["targets"]
        lines += ["", "## 你指定的目标情景", "",
            f"全部目标同时代入时，IBI 为 {target['ibi_mg_l']:.6g} mg/L，变化为 {target['ibi_delta']:+.6g} mg/L。",
            "", SCENARIO_NOTE]
    lines += ["", f"边界：{BOUNDARY}", ""]
    (args.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
