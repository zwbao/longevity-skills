"""Complete-measurement five-component allostatic load, offline standard library."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (TITLE, BOUNDARY, INPUT_UNITS, CUTPOINTS, LOW_POINT,
                     HIGH_POINT, HIGH_LOAD_MIN, COMPONENT_LABELS, AGE_BOUNDS,
                     VALIDATION_NOTE, SCENARIO_NOTE)


def marker_point(key, value):
    return HIGH_POINT if value >= CUTPOINTS[key] else LOW_POINT


def classify(score):
    return '高负荷' if score >= HIGH_LOAD_MIN else '未达高负荷分界'


def compute(values):
    points = {key: marker_point(key, value) for key, value in values.items()}
    components = {
        'blood_pressure_point': max(points['sbp_mmhg'], points['dbp_mmhg']),
        'hba1c_point': points['hba1c_pct'], 'crp_point': points['crp_mg_dl'],
        'bmi_point': points['bmi_kg_m2'], 'cholesterol_point': points['tc_mg_dl'],
    }
    score = sum(components.values())
    return {'allostatic_load_score': score, 'load_category': classify(score), **components}


def levers(values, targets):
    current = compute(values)
    payload = {'schema': 'longevity-levers/1', 'model': 'streamlined-allostatic-load',
               'model_zh': TITLE, 'current': current, 'sensitivity': [],
               'levers': [], 'note_zh': SCENARIO_NOTE}
    for key, value in values.items():
        payload['sensitivity'].append({
            'key': key, 'unit': INPUT_UNITS[key], 'value': value,
            'score_per_unit': None, 'cutpoint': CUTPOINTS[key],
            'distance_to_cutpoint': CUTPOINTS[key] - value,
            'marker_point': marker_point(key, value),
            'note_zh': '阈值及距离只描述评分规则，不是健康目标；血压两项共用一个得分。',
        })
    for key, value in targets.items():
        one = compute({**values, key: value})
        payload['levers'].append({'key': key, 'unit': INPUT_UNITS[key],
                                  'from': values[key], 'to': value, **one,
                                  'allostatic_load_score_delta': one['allostatic_load_score'] - current['allostatic_load_score']})
    if targets:
        combined = compute({**values, **targets})
        payload['targets'] = {'values': targets, **combined,
                              'allostatic_load_score_delta': combined['allostatic_load_score'] - current['allostatic_load_score']}
    return payload


def problem(key, message, kind='invalid'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError, csv.Error) as exc:
        return {}, [problem('file', f'无法读取测量文件：{exc}')]
    issues = list(collected.problems)
    for name in collected.unmatched:
        issues.append(problem('file', f'未识别项目「{name}」，请核对项目名。'))
    return collected.values, issues


def fail(out, manifest, issues):
    path = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    first, rest = path.read_text().split('\n', 1)
    path.write_text(first + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + rest)
    skillkit.write_result(out, manifest, {x['key']: None for x in manifest['outputs']})
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='测量时年龄，岁；不参与计分')
    parser.add_argument('--sex', help='可选背景；不参与计分')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'problems.json', 'result.json', 'levers.json'):
        (args.out / name).unlink(missing_ok=True)
    values, issues = collect(args.measurements, manifest)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        issues.extend(skillkit.check_scalar(manifest, 'age', age))
    except (ValueError, TypeError):
        issues.append(problem('age', '测量时年龄须为有限数值，单位为岁。'))
    if args.sex is not None and args.sex not in ('male', 'female', 'other', 'unknown', '男', '女'):
        issues.append(problem('sex', '性别接受 male/female/other/unknown/男/女。'))
    if 'sbp_mmhg' in values and 'dbp_mmhg' in values and values['sbp_mmhg'] <= values['dbp_mmhg']:
        issues.append(problem('sbp_mmhg', '收缩压应高于舒张压，请核对两项是否填反。'))
    targets = {}
    if args.targets:
        optional = {**manifest, 'inputs': [{**x, 'required': False} for x in manifest['inputs']]}
        targets, target_issues = collect(args.targets, optional)
        issues.extend(target_issues)
        if not targets and not target_issues:
            issues.append(problem('targets', '目标文件没有可读取的测量目标。', 'missing'))
        # Each individual and combined scenario must describe coherent pressures.
        scenarios = [{**values, key: value} for key, value in targets.items()]
        scenarios.append({**values, **targets})
        if any('sbp_mmhg' in x and 'dbp_mmhg' in x and x['sbp_mmhg'] <= x['dbp_mmhg'] for x in scenarios):
            issues.append(problem('targets', '单项目标或合并目标中的收缩压不高于舒张压，请核对目标。'))
    if issues:
        return fail(args.out, manifest, issues)
    result = compute(values)
    scenario = levers(values, targets)
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的评分', '',
             VALIDATION_NOTE, '',
             f"精简应激负荷：{result['allostatic_load_score']} 分；分组：{result['load_category']}。",
             f'按正文五项合计，可能范围为 {LOW_POINT}–{len(COMPONENT_LABELS)} 分；按表 2，总分 ≥{HIGH_LOAD_MIN} 为高负荷。',
             '这是一组生理指标的计分，不代表你主观压力的大小；未达分界也不能排除心理困扰。', '',
             '| 评分项目 | 得分 |', '|---|---:|']
    lines += [f'| {label} | {result[key]} |' for key, label in COMPONENT_LABELS.items()]
    lines += ['', '## 本次使用的测量', '', '| 指标 | 测量值 | 计分阈值 |', '|---|---:|---:|']
    labels = {x['key']: x['label_zh'] for x in manifest['inputs']}
    lines += [f'| {labels[key]} | {value:g} {INPUT_UNITS[key]} | ≥{CUTPOINTS[key]:g} {INPUT_UNITS[key]} |'
              for key, value in values.items()]
    lines += ['', f'测量时年龄：{age:g} 岁；年龄及性别不改变本评分。',
              '本次使用完整实测值；不根据诊断史或用药史额外加分，不进行缺失值插补。']
    if not AGE_BOUNDS[0] <= age <= AGE_BOUNDS[1]:
        lines += [f'你的年龄超出原研究入组的 {AGE_BOUNDS[0]}–{AGE_BOUNDS[1]} 岁范围；这里只作规则计分，人群关联不能直接外推。']
    if targets:
        target = scenario['targets']
        lines += ['', '## 你指定的数值情景', '',
                  f"全部目标代入后：{target['allostatic_load_score']} 分；{target['load_category']}；分数变化 {target['allostatic_load_score_delta']:+g}。",
                  SCENARIO_NOTE]
    lines += ['', f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
