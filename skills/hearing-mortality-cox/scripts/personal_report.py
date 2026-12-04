"""Complete-profile contrasts for the published IPD Cox model."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (DISCRETE, OUTPUT_KEYS, PROFILE_UNITS, TARGET_KEYS, TERM_HR)

TITLE = "听力相关死亡危险的情境比较"
BOUNDARY = ("这是观察性队列中附表4模型的关联性换算，不是个人绝对死亡概率、"
            "预期寿命或改变听力、体重、吸烟和助听器使用后的因果效果；"
            "不能据此开始、停用或调整药物，也不据此决定助听器的使用。")


def terms(profile):
    result = {k: v for k, v in profile.items() if k != "smoking_status"}
    result["current_smoker"] = int(profile["smoking_status"] == 1)
    result["past_smoker"] = int(profile["smoking_status"] == 2)
    return result


def evaluate(current, reference):
    x, r = terms(current), terms(reference)
    return {output: math.exp(math.fsum(math.log(hr[i]) * (x[k] - r[k])
                                     for k, hr in TERM_HR.items()))
            for i, output in enumerate(OUTPUT_KEYS)}


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, target=False):
    # Target files can contain only current modifiable/scenario inputs;
    # use the same skillkit conversion and validation rules.
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem("targets" if target else "measurements", "file", f"无法读取输入表：{exc}")]
    problems = [p for p in collected.problems if not (target and p.kind == "missing")]
    if collected.unmatched:
        problems.append(problem("input", "unknown", "未识别的项目：" + "、".join(collected.unmatched)))
    for key, value in collected.values.items():
        base = key.removeprefix("reference_")
        if base in DISCRETE and value != int(value):
            problems.append(problem(key, "category", "分类项目须使用说明中的整数编码，不接受小数。"))
        if target and key not in TARGET_KEYS:
            problems.append(problem(key, "target", "目标只接受当前听阈、BMI、吸烟状态和助听器使用；参照及病史保持固定。"))
    if target and not collected.values and not problems:
        problems.append(problem("targets", "missing", "目标表没有可计算项目。"))
    return collected.values, problems


def make_levers(current, reference, targets, manifest):
    result = evaluate(current, reference)
    specs = {s["key"]: s for s in manifest["inputs"]}
    sensitivity = []
    for key in PROFILE_UNITS:
        input_key = "sex" if key == "male" else key
        spec = specs[input_key]
        item = {"key": input_key, "label_zh": spec["label_zh"],
                "unit": PROFILE_UNITS[key], "value": current[key],
                "modifiable": key in TARGET_KEYS}
        if key in DISCRETE:
            # Categories have finite contrasts, not derivatives at fractional codes.
            levels = (0, 1, 2) if key == "smoking_status" else (0, 1)
            item["contrasts"] = [
                {"to": level, "outputs": evaluate(dict(current, **{key: level}), reference)}
                for level in levels if level != current[key]]
            if key == "male":
                item["value"] = "male" if current[key] else "female"
                for contrast in item["contrasts"]:
                    contrast["to"] = "male" if contrast["to"] else "female"
        else:
            item["hr_per_unit"] = {
                output: result[output] * math.log(TERM_HR[key][i])
                for i, output in enumerate(OUTPUT_KEYS)}
        sensitivity.append(item)
    payload = {"schema": "longevity-levers/1", "model": "hearing-mortality-cox",
               "model_zh": TITLE, "current": result, "reference": reference,
               "sensitivity": sensitivity, "levers": [], "note_zh": BOUNDARY,
               "validation_status": "draft"}
    if targets:
        for key, value in targets.items():
            moved = evaluate(dict(current, **{key: value}), reference)
            payload["levers"].append({"key": key, "label_zh": specs[key]["label_zh"],
                "unit": PROFILE_UNITS[key], "from": current[key], "to": value,
                "outputs": moved, "change": {k: moved[k] - result[k] for k in OUTPUT_KEYS}})
        payload["targets"] = {"values": targets,
                              "outputs": evaluate(dict(current, **targets), reference),
                              "note_zh": "仅为用户指定情境的模型换算，不是目标推荐或干预收益。"}
    return payload


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--measurements", type=Path)
    parser.add_argument("--age")
    parser.add_argument("--sex")
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ("result.json", "levers.json", "report.md", "problems.json"):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, "age", age)
    except (ValueError, TypeError):
        age = None
        problems.append(problem("age", "parse", "年龄需要有限数值，单位为岁。"))
    sex = (args.sex or "").strip().lower()
    sex_values = {"male": 1, "男": 1, "female": 0, "女": 0}
    if sex not in sex_values:
        problems.append(problem("sex", "missing" if not sex else "category", "请提供论文使用的性别分类：male/男 或 female/女。"))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, target=True)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text().split("\n", 1)[1].replace("边界:", "边界：")
        path.write_text("\n".join([f"# {TITLE}", "", *paper_card_lines(), "", body]), encoding="utf-8")
        return skillkit.EXIT_INPUT_PROBLEM

    current = {k: values[k] for k in PROFILE_UNITS if k not in {"age", "male"}}
    current.update(age=age, male=sex_values[sex])
    reference = {k: values["reference_" + k] for k in PROFILE_UNITS}
    outputs = evaluate(current, reference)
    levers = make_levers(current, reference, targets, manifest)
    specs = {s["key"]: s for s in manifest["inputs"]}
    lines = [f"# {TITLE}", "", *paper_card_lines(), "", "## 情境比较", "",
             "暂定计算：已核对附表4各项HR，但没有论文印出的完整个人预测示例可供复现。",
             "采用IPD合并队列的附表4模型；分子为当前资料，分母为你指定的参照资料。",
             "仅接收双方年龄20–97岁、较好耳四频平均听阈至少20 dB HL、全部协变量已知的情境。",
             "参照不是普通人平均值或健康标准；两个情境是在同一模型、同一时间下比较。", "",
             "| 项目 | 当前 | 参照 | 单位 |", "| --- | ---: | ---: | --- |"]
    for key in PROFILE_UNITS:
        label = specs[key]["label_zh"] if key in specs else "性别（男=1，女=0）"
        lines.append(f"| {label} | {current[key]:g} | {reference[key]:g} | {PROFILE_UNITS[key]} |")
    lines += ["", f"全因死亡相对危险比：{outputs['all_cause_hr']:.4f}",
              f"心血管死亡相对危险比：{outputs['cvd_hr']:.4f}", "",
              "数值为瞬时危险之比；1表示两个情境在本模型中相同，不表示没有死亡风险。",
              "没有基线生存函数，因此不计算绝对死亡概率、十年风险或寿命；没有系数协方差矩阵，因此不合成置信区间。",
              "这里使用同时列出助听器变量的附表4，不能与正文表2、表3或挪威复现模型的系数混用。",
              "原文对附表4样本范围的说明与表头人数存在不一致；本工具保守限于已有听力损失者。",
              "听阈是0.5、1、2、4 kHz气导听阈在各耳分别取均值后较低的那个值；不是戴助听器后的功能增益或dB SPL。",
              "病史和既往噪声暴露不因治疗或目标情境而自动清零。BMI、噪声等HR低于1不能解释为增重或增加暴露有益。"]
    if targets:
        lines += ["", "## 目标情境", "", "以下只代入你给出的情境，参照固定；不把观察性关联解释为干预效果。"]
        for key, value in targets.items():
            lines.append(f"- {specs[key]['label_zh']}：{current[key]:g} → {value:g} {PROFILE_UNITS[key]}")
        moved = levers["targets"]["outputs"]
        lines += [f"全因死亡相对危险比：{moved['all_cause_hr']:.4f}",
                  f"心血管死亡相对危险比：{moved['cvd_hr']:.4f}"]
    lines += ["", f"边界：{BOUNDARY}"]
    (args.out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / "levers.json").write_text(json.dumps(levers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
