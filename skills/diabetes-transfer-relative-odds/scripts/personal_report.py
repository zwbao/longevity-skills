#!/usr/bin/env python3
"""Conditional within-model odds contrast using rounded published ORs."""
import argparse
import copy
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (GATEWAY, HRS, MODELS, SOURCES, COMMON_KEYS, SMOKING,
                     EDUCATION, TITLE, BOUNDARY, keys_for, outcome_for)


def term_logs(model, values):
    family, group = model.split('-', 1)
    ors = (HRS if family == 'hrs' else GATEWAY)[group]
    terms = {'age_years': math.log(ors[0]) * values['age_years'],
             'female': math.log(ors[1]) * values['female']}
    smoking = int(values['smoking_status'])
    if family == 'gateway':
        terms['smoking_status'] = math.log(ors[2]) * (smoking != 2)
    else:
        terms['smoking_status'] = math.log((1.0, ors[2], ors[3])[smoking])
        terms['bmi_kg_m2'] = math.log(ors[4]) * values['bmi_kg_m2']
        terms['education'] = math.log((1.0, *ors[5:])[int(values['education']) - 1])
    return terms


def relative_odds(model, current, reference):
    a, b = term_logs(model, current), term_logs(model, reference)
    return math.exp(math.fsum(a[k] - b[k] for k in a))


def problem(key, message, kind='invalid'):
    return skillkit.Problem(key, key, kind, message)


def read_profile(path, manifest, model, role, partial=False, extra=()):
    active = set(keys_for(model))
    local = copy.deepcopy(manifest)
    local['inputs'] = [s for s in local['inputs'] if s['key'] in active]
    for s in local['inputs']:
        s['from'] = 'measurements'
        s['required'] = not partial
    try:
        rows = skillkit.read_rows(path) if path else []
        if path and not rows:
            return {}, [problem(role, f'{role}文件为空。')]
        if rows and extra:
            fields = rows[0].keys()
            name_col = skillkit._column(fields, skillkit.NAME_COLUMNS)
            value_col = skillkit._column(fields, skillkit.VALUE_COLUMNS)
            unit_col = skillkit._column(fields, skillkit.UNIT_COLUMNS)
            if name_col and value_col:
                rows = [{'marker': r.get(name_col, ''), 'value': r.get(value_col, ''),
                         'unit': r.get(unit_col, '')} for r in rows]
        found = skillkit.collect_measurements(rows + list(extra), local)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem(role, f'{role}文件无法读取：{exc}')]
    issues = found.problems
    issues += [problem(k, f'{role}包含不支持的项目：{k}；本模式只比较 {"、".join(keys_for(model))}。') for k in found.unmatched]
    for k in ('female', 'smoking_status', 'education'):
        if k in found.values and not found.values[k].is_integer():
            issues.append(problem(k, f'{role}中的 {k} 必须是整数分类代码。'))
    if partial and not found.values and not issues:
        issues.append(problem(role, '目标文件没有可计算的目标。'))
    for p in issues:
        if not p.message_zh.startswith(role):
            p.message_zh = f'{role}：{p.message_zh}'
    return found.values, issues


def levers(model, current, reference, targets):
    base = relative_odds(model, current, reference)
    sensitivities, changes = [], []
    ors = (HRS if model.startswith('hrs-') else GATEWAY)[model.split('-', 1)[1]]
    for key in keys_for(model):
        if key in ('age_years', 'bmi_kg_m2'):
            beta = math.log(ors[0 if key == 'age_years' else 4])
            sensitivities.append({'key': key, 'kind': 'continuous', 'or_derivative_per_unit': base * beta})
        else:
            categories = range(2) if key == 'female' else range(3) if key == 'smoking_status' else range(1, 6)
            sensitivities.append({'key': key, 'kind': 'categorical', 'contrasts': [
                {'to': v, 'relative_odds_ratio': relative_odds(model, {**current, key: v}, reference)}
                for v in categories]})
    for key, value in targets.items():
        alone = relative_odds(model, {**current, key: value}, reference)
        changes.append({'key': key, 'from': current[key], 'to': value,
                        'relative_odds_ratio': alone, 'or_delta': alone - base,
                        'odds_multiplier_vs_current': alone / base})
    combined = relative_odds(model, {**current, **targets}, reference) if targets else None
    return {'schema': 'longevity-levers/1', 'skill': 'diabetes-transfer-relative-odds',
            'model': model, 'reference': reference, 'inputs': current,
            'current': {'relative_odds_ratio': base}, 'sensitivity': sensitivities,
            'targets': None if combined is None else {'relative_odds_ratio': combined,
                'or_delta': combined - base, 'odds_multiplier_vs_current': combined / base},
            'levers': changes, 'boundary_zh': BOUNDARY}


def display(key, value):
    if key == 'smoking_status':
        return SMOKING[int(value)]
    if key == 'female':
        return '女性' if value else '男性'
    if key == 'education':
        return EDUCATION[int(value)]
    return f'{value:g}'


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--model')
    parser.add_argument('--diabetes', help='已确诊糖尿病填1；仅作适用性检查')
    parser.add_argument('--age', help='可替代当前资料中的 age_years 行')
    parser.add_argument('--sex', help='可替代当前资料中的 female 行：male/female/男/女')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('problems.json', 'result.json', 'levers.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    issues = []
    if args.model not in MODELS:
        issues.append(problem('model', '请选择同一目标分组模型：' + ', '.join(MODELS)))
    if args.diabetes != '1':
        issues.append(problem('diabetes', '本方法限已确诊糖尿病者；确认后用 --diabetes 1。'))
    if args.reference is None:
        issues.append(problem('reference', '缺少明确的比较资料文件 --reference；不自动设定参照人。', 'missing'))
    extra = []
    if args.age is not None:
        extra.append({'marker': 'age_years', 'value': args.age, 'unit': 'a'})
    if args.sex is not None:
        sex = {'male': '0', 'female': '1', '男': '0', '女': '1', '男性': '0', '女性': '1'}.get(args.sex.lower())
        if sex is None:
            issues.append(problem('female', '--sex 只接受 male/female/男/女，不能推断。'))
        else:
            extra.append({'marker': 'female', 'value': sex, 'unit': '1'})
    current, reference, targets = {}, {}, {}
    if args.model in MODELS:
        current, errors = read_profile(args.measurements, manifest, args.model, '当前资料', extra=extra)
        issues += errors
        reference, errors = read_profile(args.reference, manifest, args.model, '比较资料')
        issues += errors
        if args.targets:
            targets, errors = read_profile(args.targets, manifest, args.model, '目标资料', partial=True)
            issues += errors
            # Scenarios only for BMI and feasible smoking transitions. Ever smoking
            # cannot be erased; sex, age and education are not behavioral targets.
            for key, value in targets.items():
                if key not in ('bmi_kg_m2', 'smoking_status'):
                    issues.append(problem(key, '目标只支持 BMI 和吸烟状态；其他项目仅用于资料比较。'))
                if key == 'smoking_status' and key in current and value != current[key]:
                    if not (current[key] == 0 and value == 1):
                        issues.append(problem(key, '吸烟情景只允许目前吸烟→既往吸烟；不能抹去吸烟史或将开始吸烟设为目标。'))
    card = [f'# {TITLE}', '', *paper_card_lines(), '']
    if issues:
        path = skillkit.write_problems(args.out, issues, TITLE, BOUNDARY)
        body = path.read_text().splitlines()[1:]
        path.write_text('\n'.join(card + body) + '\n', encoding='utf-8')
        skillkit.write_result(args.out, manifest, {s['key']: None for s in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    model = args.model
    result = relative_odds(model, current, reference)
    logs, ref_logs = term_logs(model, current), term_logs(model, reference)
    labels = {s['key']: s['label_zh'] for s in manifest['inputs']}
    lines = card + [f'目标分组：{model}；借用信息的来源：{SOURCES[model]}。',
        f'结局：{outcome_for(model)}。', '', '| 项目 | 当前资料 | 比较资料 | 单项优势倍数 |',
        '|---|---:|---:|---:|']
    for key in keys_for(model):
        lines.append(f'| {labels[key]} | {display(key, current[key])} | {display(key, reference[key])} | {math.exp(logs[key] - ref_logs[key]):.4f} |')
    fixed = ('财富、糖尿病治疗类型、Medicare、Medicaid 和私人保险' if model.startswith('hrs-')
             else '糖尿病治疗、降压药、医疗保险和 PPP 社会经济指标')
    lines += ['', f'当前资料相对于比较资料的条件优势比约为 **{result:.4f}**。',
              '优势是发生概率与不发生概率之比；这里的倍数不能读成患病概率的倍数。',
              f'上述比较假定两份资料的{fixed}完全相同，因此这些项抵消，无需填写，也未填零。',
              '使用表中四舍五入的 OR；单项显示为 1 不代表没有关联。未发布截距，未计算绝对概率；未发布系数协方差，未计算组合置信区间。',
              '已核对单项 OR 运算，但没有论文印出的完整个人预测实例可复现。']
    if model == 'gateway-share':
        lines.append('SHARE 的吸烟变量在补充表 S3 中约 99% 缺失，依赖插补；此分组吸烟对比尤其不确定。')
    if model.startswith('gateway-'):
        lines.append('Gateway 只区分曾经与从不吸烟；目前吸烟变为既往吸烟后，模型中的吸烟史不变，不能据此估计戒烟收益。')
    else:
        lines.append('HRS 分组来自美国调查中的自报种族／族裔类别；不能把 Other 自动解释为中国人或亚洲人，也不能比较不同分组的绝对水平。')
    lever = levers(model, current, reference, targets)
    if targets:
        lines += ['', f'指定情景下，相对于同一比较资料的优势比约为 {lever["targets"]["relative_odds_ratio"]:.4f}。',
                  '这只是将目标值代入同一横断面模型，不是行为改变后的收益预测。']
    lines += ['', f'边界：{BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, {'relative_odds_ratio': result,
        'log_odds_difference': math.log(result), 'model': model, 'outcome': outcome_for(model)})
    (args.out / 'levers.json').write_text(json.dumps(lever, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
