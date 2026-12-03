#!/usr/bin/env python3
"""Original CAIDE models (2006), offline, standard library only."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE_CUTS, EDUCATION_CUTS, THRESHOLDS, CATEGORY_NAMES, SCORES,
                     RISK_COEFFICIENTS, GROUPS, CUTOFFS, SCORE_MAX, INPUT_RANGES,
                     MODIFIABLE, PROBE_STEPS, ACTIVITY_NOTE, BOUNDARY, LEVER_NOTE)

TITLE = 'CAIDE中年痴呆风险评分'


def classify(key, value):
    if key == 'age':
        return 'lt47' if value < AGE_CUTS[0] else ('47to53' if value <= AGE_CUTS[1] else 'gt53')
    if key == 'education_years':
        return 'le6' if value <= EDUCATION_CUTS[0] else ('ge10' if value >= EDUCATION_CUTS[1] else '7to9')
    if key in THRESHOLDS:
        return CATEGORY_NAMES[key][int(value > THRESHOLDS[key])]
    return {'sex': {0: 'female', 1: 'male'},
            'physical_activity_active': {0: 'inactive', 1: 'active'},
            'apoe_e4_carrier': {0: 'non_e4', 1: 'e4'}}[key][value]


def points(key, value, model):
    if key == 'apoe_e4_carrier' and model == 1:
        return 0
    return SCORES[model][key][classify(key, value)]


def lookup(score, model):
    for low, high, pct in GROUPS[model]:
        if low <= score <= high:
            return f'{low}–{high}', pct
    raise ValueError('Score outside the published table')


def compute_categories(categories, model):
    terms = {key + '_points': mapping[categories[key]] for key, mapping in SCORES[model].items()}
    total = sum(terms.values())
    b0, b1, b2 = RISK_COEFFICIENTS[model]
    risk = 100 / (1 + math.exp(-(b0 + b1 + b2 * total)))
    group, observed = lookup(total, model)
    if model == 1:
        terms['apoe_e4_carrier_points'] = None
    return {**terms, 'model': str(model), 'total_score': total,
            'dementia_20y_pct': risk, 'score_group': group, 'group_observed_pct': observed,
            'threshold_category': '达到论文研究切点' if total >= CUTOFFS[model] else '低于论文研究切点'}


def compute(values, model):
    return compute_categories({key: classify(key, values[key]) for key in SCORES[model]}, model)


def scenario_delta(moved, current):
    return {'score_delta': moved['total_score'] - current['total_score'],
            'risk_delta_percentage_points': moved['dementia_20y_pct'] - current['dementia_20y_pct']}


def levers(values, model, targets, manifest):
    specs = {s['key']: s for s in manifest['inputs']}
    current = compute(values, model)
    sensitivity = []
    for key in SCORES[model]:
        value = values[key]
        if key in ('sex', 'physical_activity_active', 'apoe_e4_carrier'):
            to = 1 - value
        else:
            step = PROBE_STEPS[key]
            to = value + step if value + step <= INPUT_RANGES[key][1] else value - step
        moved = compute(dict(values, **{key: to}), model)
        row = {'key': key, 'label_zh': specs[key]['label_zh'], 'unit': specs[key]['unit'],
               'value': value, 'to': to, 'step': to - value, 'method': 'finite_change',
               'not_a_target': key not in MODIFIABLE, **scenario_delta(moved, current)}
        if key in THRESHOLDS:
            # Discrete jump evaluated by replacing only this printed category;
            # this is threshold information, not an automatically proposed goal.
            lower, higher = CATEGORY_NAMES[key]
            jump = SCORES[model][key][higher] - SCORES[model][key][lower]
            row.update(cutoff=THRESHOLDS[key], higher_side='>', score_jump=jump)
        sensitivity.append(row)
    payload = {'schema': 'longevity-levers/1', 'model': manifest['name'] + '-model-' + str(model),
               'model_zh': TITLE, 'current': current, 'sensitivity': sensitivity,
               'levers': [], 'note_zh': LEVER_NOTE}
    for key, target in targets.items():
        moved = compute(dict(values, **{key: target}), model)
        payload['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'],
                                  'unit': specs[key]['unit'], 'from': values[key], 'to': target,
                                  **moved, **scenario_delta(moved, current)})
    if targets:
        moved = compute(dict(values, **targets), model)
        payload['targets'] = {'values': targets, **moved, **scenario_delta(moved, current)}
    return payload


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, *, targets=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError, csv.Error) as exc:
        return {}, [problem('targets' if targets else 'measurements', 'file', f'无法读取表格：{exc}')]
    problems = list(collected.problems)
    problems += [problem(name, 'unknown', f'无法识别项目「{name}」，请核对名称；目标文件只接受收缩压、BMI、总胆固醇和体力活动活跃状态。')
                 for name in collected.unmatched]
    for key in ('physical_activity_active', 'apoe_e4_carrier'):
        if key in collected.values and collected.values[key] not in (0, 1):
            problems.append(problem(key, 'category', f'{key}只接受0或1，未知不能填0。'))
    if 'education_years' in collected.values and not collected.values['education_years'].is_integer():
        problems.append(problem('education_years', 'category', '受教育年数请填写已完成的整年数，不能自动舍入。'))
    if targets and not collected.values and not problems:
        problems.append(problem('targets', 'missing', '目标文件没有可读取的目标值。'))
    return collected.values, problems


def read_age(raw, manifest):
    if raw is None:
        return None, skillkit.check_scalar(manifest, 'age', None)
    try:
        age = skillkit.parse_number(raw)
    except ValueError:
        return None, [problem('age', 'parse', '基线年龄必须是已满周岁的整数。')]
    issues = skillkit.check_scalar(manifest, 'age', age)
    if not issues and not age.is_integer():
        issues.append(problem('age', 'category', '基线年龄请填写已满周岁整数。'))
    return age, issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='这组测量时的已满周岁，39–64')
    parser.add_argument('--sex', help='male/female或男/女，按论文的分类')
    parser.add_argument('--model', default='1', help='1=基础模型（默认）；2=含APOE模型')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('report.md', 'result.json', 'levers.json', 'problems.json'):
        (args.out / filename).unlink(missing_ok=True)
    problems = []
    model = int(args.model) if args.model in ('1', '2') else None
    if model is None:
        problems.append(problem('model', 'category', '模型只接受1（基础）或2（含APOE）。'))
    effective = {**manifest, 'inputs': [{**s, 'required': True} if s['key'] == 'apoe_e4_carrier' and model == 2 else s
                                      for s in manifest['inputs']]}
    values, issues = collect(args.measurements, effective)
    problems += issues
    age, issues = read_age(args.age, manifest)
    problems += issues
    if args.sex is None:
        sex = None
        problems += skillkit.check_scalar(manifest, 'sex', None)
    else:
        sex = {'male': 1, 'female': 0, '男': 1, '女': 0}.get(args.sex.strip().lower())
        if sex is None:
            problems.append(problem('sex', 'category', '性别只接受male/female或男/女，不能猜测。'))
        else:
            problems += skillkit.check_scalar(manifest, 'sex', sex)
    targets = {}
    if args.targets is not None:
        target_manifest = {**manifest, 'inputs': [{**s, 'required': False} for s in manifest['inputs'] if s['key'] in MODIFIABLE]}
        targets, issues = collect(args.targets, target_manifest, targets=True)
        problems += issues
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    values.update(age=age, sex=sex)
    result = compute(values, model)
    scenario = levers(values, model, targets, manifest)
    labels = {s['key']: s for s in manifest['inputs']}
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的评分', '',
             f"模型{model}；总分：**{result['total_score']}分**（0–{SCORE_MAX[model]}分）。",
             f"约20年风险的方程估计：**{result['dementia_20y_pct']:.2f}%**。",
             f"原队列分组观察概率：{result['group_observed_pct']:.1f}%（表3的{result['score_group']}分组）。",
             '方程估计按总分计算；分组观察值是原队列该档的发生比例，两者不能互换。', '',
             '| 项目 | 输入 | 得分 |', '|---|---|---|']
    for key in SCORES[model]:
        value = values[key]
        if key == 'sex':
            display = '男' if value else '女'
        elif key == 'physical_activity_active':
            display = '活跃' if value else '不活跃'
        elif key == 'apoe_e4_carrier':
            display = '携带' if value else '非携带'
        else:
            display = f"{value:g} {'年' if labels[key]['unit'] == 'a' else labels[key]['unit']}"
        lines.append(f"| {labels[key]['label_zh']} | {display} | {result[key + '_points']} |")
    lines += ['', ACTIVITY_NOTE,
              f"{result['threshold_category']}（模型{model}的研究切点为≥{CUTOFFS[model]}分）；这不是诊断或治疗阈值。",
              '适用背景：芬兰东部中年基线、存活至晚年并复查的人群。原研究未做独立外部验证；低分也不能排除未来痴呆。']
    if model == 1 and 'apoe_e4_carrier' in values:
        lines.append('本次选择基础模型，已提供的APOE状态不参与计分。')
    if targets:
        moved = scenario['targets']
        lines += ['', '## 你提供的目标情景', '',
                  f"全部目标同时达到：{moved['total_score']}分（{moved['score_delta']:+g}分），"
                  f"方程估计{moved['dementia_20y_pct']:.2f}%（{moved['risk_delta_percentage_points']:+.2f}个百分点）。", '',
                  '| 单项目标 | 当前→目标 | 单独达到时总分 | 方程估计变化（百分点） |', '|---|---|---|---|']
        for item in scenario['levers']:
            lines.append(f"| {item['label_zh']} | {item['from']:g}→{item['to']:g} {item['unit']} | "
                         f"{item['total_score']} | {item['risk_delta_percentage_points']:+.2f} |")
    lines += ['', LEVER_NOTE, '', '边界：' + BOUNDARY, '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
