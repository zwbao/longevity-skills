#!/usr/bin/env python3
"""Offline CAIDE 2006 integer scores and score-based 20-year risk models."""
import argparse
import copy
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (TITLE, BOUNDARY, AGE_CUTS, EDUCATION_CUTS, MEASURED_CUTS,
                     POINTS, RISK_COEFFICIENTS, CATEGORIES, SCREENING_CUTS,
                     MODIFIABLE, INTEGER_KEYS)


def risk_percent(score, model):
    b0, b1, b2 = RISK_COEFFICIENTS[model]
    return 100 / (1 + math.exp(-(b0 + b1 + b2 * score)))


def category(score, model):
    for low, high, observed in CATEGORIES[model]:
        if low <= score <= high:
            return f'{low}–{high}', observed
    raise ValueError('score outside printed table')


def components(values, model):
    age = values['age']
    education = values['education_years']
    indices = {'age': 0 if age < AGE_CUTS[0] else (1 if age <= AGE_CUTS[1] else 2),
               'education_years': 0 if education < EDUCATION_CUTS[0] else (1 if education < EDUCATION_CUTS[1] else 2),
               'sex': int(values['sex'] == 'male'), 'active_binary': int(values['active_binary'])}
    indices.update({key: int(values[key] > cut) for key, cut in MEASURED_CUTS.items()})
    if model == 'apoe':
        indices['apoe4_binary'] = int(values['apoe4_binary'])
    return {key: POINTS[model][key][index] for key, index in indices.items()}


def calculate(values, model='basic'):
    terms = components(values, model)
    score = sum(terms.values())
    group, observed = category(score, model)
    return {'model': model, 'caide_score': score, 'risk_20y_pct': risk_percent(score, model),
            'score_category': group, 'category_observed_pct': observed,
            'screening_cutoff_met': '达到论文筛查切点' if score >= SCREENING_CUTS[model] else '未达到论文筛查切点',
            **{key + '_points': points for key, points in terms.items()}}


def levers(values, targets, model, manifest):
    current = calculate(values, model)
    specs = {s['key']: s for s in manifest['inputs']}
    terms = components(values, model)
    sensitivity = []
    # Step functions have no useful smooth derivative. Enumerate every printed
    # category contribution, changing one input's category at a time.
    for key, points in terms.items():
        alternatives = []
        for other in sorted(set(POINTS[model][key])):
            if other == points:
                continue
            score = current['caide_score'] - points + other
            alternatives.append({'points': other, 'caide_score': score,
                                 'caide_score_delta': other - points,
                                 'risk_20y_pct': risk_percent(score, model),
                                 'risk_delta_pct': risk_percent(score, model) - current['risk_20y_pct']})
        sensitivity.append({'key': key, 'label_zh': specs[key]['label_zh'],
                            'unit': specs[key].get('unit', ''), 'value': values[key],
                            'points': points, 'modifiable': key in MODIFIABLE,
                            'kind': 'category_contrasts', 'alternatives': alternatives})
    payload = {'schema': 'longevity-levers/1', 'model': 'caide_' + model,
               'model_zh': 'CAIDE 2006 ' + ('基础版' if model == 'basic' else 'APOE版'),
               'current': current, 'sensitivity': sensitivity, 'levers': [],
               'note_zh': '这是阶梯评分；敏感度列出各输入改到其他论文分档的模型差值，同一分档内变化为零。年龄、性别、教育和APOE只作分档对照，不是可设目标的杠杆。所有变化均非干预效果。'}
    if targets:
        for key, target in targets.items():
            moved = calculate(values | {key: target}, model)
            payload['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'],
                'unit': specs[key]['unit'], 'from': values[key], 'to': target,
                'caide_score': moved['caide_score'], 'risk_20y_pct': moved['risk_20y_pct'],
                'caide_score_delta': moved['caide_score'] - current['caide_score'],
                'risk_delta_pct': moved['risk_20y_pct'] - current['risk_20y_pct']})
        together = calculate(values | targets, model)
        payload['targets'] = {'values': targets, **together,
            'caide_score_delta': together['caide_score'] - current['caide_score'],
            'risk_delta_pct': together['risk_20y_pct'] - current['risk_20y_pct']}
    return payload


def problem(key, message, kind='value'):
    return skillkit.Problem(key, key, kind, message)


def read_file(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem('file', f'无法读取输入表格：{exc}', 'file')]
    problems = list(collected.problems)
    problems.extend(problem(name, f'无法识别项目：{name}。', 'unknown') for name in collected.unmatched)
    problems.extend(integer_problems(collected.values))
    return collected.values, problems


def integer_problems(values):
    return [problem(key, f'{key} 必须是整数；年龄用周岁、教育用已完成年数，二元项目只填0或1。')
            for key in INTEGER_KEYS if key in values and not float(values[key]).is_integer()]


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='测量时周岁（39–64）')
    parser.add_argument('--sex', help='male/female，男/女')
    parser.add_argument('--model', choices=['basic', 'apoe'], default='basic')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json', 'levers.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    run_manifest = copy.deepcopy(manifest)
    if args.model == 'apoe':
        skillkit.spec_by_key(run_manifest, 'apoe4_binary')['required'] = True
    values, problems = read_file(args.measurements, run_manifest)
    try:
        age = None if args.age is None else skillkit.parse_number(args.age)
        problems += skillkit.check_scalar(manifest, 'age', age)
        if age is not None:
            values['age'] = age
            problems += integer_problems({'age': age})
    except ValueError:
        problems.append(problem('age', '年龄必须为有限数值，按测量时周岁填写。'))
    sexes = {'male': 'male', 'female': 'female', 'm': 'male', 'f': 'female', '男': 'male', '女': 'female'}
    sex = sexes.get((args.sex or '').strip().lower())
    if sex is None:
        problems.append(problem('sex', '请填写论文使用的性别分类：male/female 或 男/女。', 'missing' if args.sex is None else 'value'))
    else:
        values['sex'] = sex
    targets = {}
    if args.targets:
        target_manifest = copy.deepcopy(manifest)
        for spec in target_manifest['inputs']:
            spec['required'] = False
        targets, target_problems = read_file(args.targets, target_manifest)
        problems += target_problems
        for key in targets:
            if key not in MODIFIABLE:
                problems.append(problem(key, f'{key} 不接受为目标；仅支持收缩压、BMI、总胆固醇和体力活动。'))
        if not targets and not target_problems:
            problems.append(problem('targets', '目标文件没有可读取的目标。'))
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        lines = report.read_text().splitlines()
        report.write_text('\n'.join(lines[:2] + paper_card_lines() + [''] + lines[2:]) + '\n')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values, args.model)
    lever = levers(values, targets, args.model, manifest)
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(lever, ensure_ascii=False, indent=2) + '\n')
    specs = {s['key']: s for s in manifest['inputs']}
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
        f"模型：{'基础版（Model 1）' if args.model == 'basic' else 'APOE版（Model 2）'}。", '',
        f"- 总分：{result['caide_score']} 分。",
        f"- 20年痴呆风险模型估计：{result['risk_20y_pct']:.2f}%。",
        f"- 所在分数组：{result['score_category']}；原研究该组观察发生比例：{result['category_observed_pct']:.1f}%（队列参照，不是你的另一份预测）。",
        f"- {result['screening_cutoff_met']}（{SCREENING_CUTS[args.model]}分）；这不是诊断阈值。", '',
        '| 输入 | 本次值 | 得分 |', '|---|---:|---:|']
    for key, points in components(values, args.model).items():
        shown = values[key]
        unit = specs[key].get('unit', '')
        if unit == 'a':
            unit = '岁' if key == 'age' else '年'
        elif unit == '1':
            unit = ''
        if key == 'sex':
            shown = '男' if shown == 'male' else '女'
        elif key == 'active_binary':
            shown = '达到论文活动定义' if shown else '未达到论文活动定义'
        elif key == 'apoe4_binary':
            shown = '携带' if shown else '不携带'
        lines.append(f"| {specs[key]['label_zh']} | {shown} {unit} | {points} |")
    if args.model == 'basic' and 'apoe4_binary' in values:
        lines += ['', '本次选择基础版，已提交的APOE状态不进入计算。']
    lines += ['', '该模型来自芬兰中年队列，基线年龄39–64岁；并未在本技能中校准为中国人群的绝对风险。输入应来自同一中年评估时期，不能混用年轻时血压与晚年血脂。',
        '体力活动“达到定义”指每周至少两次、每次至少20–30分钟且引起出汗和气促的休闲活动；这是研究分类定义，不是运动处方。',
        '收缩压140 mmHg、BMI 30 kg/m²、总胆固醇6.5 mmol/L本身均不加分，必须超过切点。', '', '## 目标情景', '', lever['note_zh']]
    if targets:
        t = lever['targets']
        lines += [f"所有目标同时达到时：{t['caide_score']}分，模型估计{t['risk_20y_pct']:.2f}%；相差{t['risk_delta_pct']:+.2f}个百分点。"]
        for row in lever['levers']:
            lines.append(f"- 仅{row['label_zh']}从{row['from']:g}变为{row['to']:g} {row['unit']}：分数变化{row['caide_score_delta']:+d}，模型风险变化{row['risk_delta_pct']:+.2f}个百分点。")
    else:
        lines += ['本次未提供目标；已记录各输入改变分档时的模型差异。']
    lines += ['', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
