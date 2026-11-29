"""Offline exact lookup of MCSA p-tau217 eTable 7, not a continuous risk equation."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import AGES, BOUNDARY, OUTPUTS, PTAU_VALUES, RISK_LABELS, TABLE_7, TITLE


def problem(key, message, kind='unsupported'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, partial=False):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError) as exc:
        return {}, [problem('measurements', f'文件无法读取：{exc}', 'file')]
    errors = [p for p in data.problems if not (partial and p.kind == 'missing')]
    if data.unmatched:
        errors.append(problem('measurements', '无法识别的输入：' + '、'.join(data.unmatched), 'unknown'))
    if partial and not data.values:
        errors.append(problem('targets', '情景文件为空或没有可用输入。', 'missing'))
    return data.values, errors


def printed_ptau(value):
    # Only absorb floating-point arithmetic noise from an exact unit conversion.
    # This is not assay rounding or a nearest-neighbor lookup.
    return next((p for p in PTAU_VALUES if math.isclose(value, p, rel_tol=1e-12, abs_tol=0)), None)


def domain_problems(values):
    errors = []
    if 'ptau217_pg_ml' in values and printed_ptau(values['ptau217_pg_ml']) is None:
        errors.append(problem('ptau217_pg_ml', 'eTable 7仅印出0.072、0.124、0.324 pg/mL；保留真实测量，不插值、不取整或就近匹配。'))
    if 'apoe_e4_carrier' in values and values['apoe_e4_carrier'] not in (0, 1):
        errors.append(problem('apoe_e4_carrier', 'APOE ε4携带状态只能为0（不携带）或1（携带至少一个）；未知不能按0填写。'))
    for key, message in [
        ('cognitively_unimpaired', '本表仅适用于采血时已确认认知未受损（CU）者；不能由无主诉自行推定，确认后填1。'),
        ('lumipulse_ruo_v2', '须确认采用Fujirebio Lumipulse G1200、G p-tau217 plasma RUO version 2，确认后填1；其他平台或版本没有换算规则。'),
    ]:
        if key in values and values[key] != 1:
            errors.append(problem(key, message))
    return errors


def lookup(age, sex, values):
    cells = TABLE_7[(age, sex, values['apoe_e4_carrier'], printed_ptau(values['ptau217_pg_ml']))]
    result = {}
    for key, (estimate, low, high) in zip(RISK_LABELS, cells):
        result.update({key: estimate, key + '_ci_low': low, key + '_ci_high': high})
    return result


def risk_values(result):
    return {key: result[key] for key in RISK_LABELS}


def delta(current, other):
    # Bound-only entries cannot be subtracted as point estimates.
    return {k: other[k] - current[k] if isinstance(other[k], (float, int))
            and isinstance(current[k], (float, int)) else None for k in RISK_LABELS}


def levers(age, sex, values, targets, manifest):
    current = risk_values(lookup(age, sex, values))
    data = {'schema': 'longevity-levers/1', 'model': manifest['name'], 'model_zh': TITLE,
            'current': current, 'sensitivity': [], 'levers': [],
            'note_zh': '仅比较eTable 7印出的基线组合，不估计连续导数。p-tau217情景不是治疗目标；差值不是降低指标后的获益。含<0.5的差值保留null，不将其换成0或0.5。'}
    for spec in manifest['inputs']:
        key = spec['key']
        entry = {'key': key, 'label_zh': spec['label_zh'], 'unit': spec.get('unit'),
                 'value': age if key == 'age' else sex if key == 'sex' else values[key],
                 'method': 'not_estimable', 'neighbors': []}
        if key == 'ptau217_pg_ml':
            entry['method'] = 'printed_point_difference'
            for p in PTAU_VALUES:
                if p == printed_ptau(values[key]):
                    continue
                other = risk_values(lookup(age, sex, {**values, key: p}))
                entry['neighbors'].append({'value': p, 'outputs': other,
                                           'delta_percentage_points': delta(current, other)})
        else:
            entry['reason_zh'] = '固定人口学条件、遗传状态或适用性条件，不作为可改变目标。'
        data['sensitivity'].append(entry)
    if targets:
        other = risk_values(lookup(age, sex, {**values, **targets}))
        data['targets'] = {'values': targets, 'outputs': other, 'delta_percentage_points': delta(current, other)}
        for key, target in targets.items():
            one = risk_values(lookup(age, sex, {**values, key: target}))
            data['levers'].append({'key': key, 'from': values[key], 'to': target, 'unit': 'pg/mL',
                                   'outputs': one, 'delta_percentage_points': delta(current, one),
                                   'note_zh': '原表不同基线浓度的情景差，非干预效应。'})
    return data


def render(age, sex, values, result, scenarios):
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的查表结果', '',
             f'采血时年龄：{age:g}岁；论文性别分组：{"女性" if sex == "female" else "男性"}；'
             f'APOE ε4：{"携带至少一个" if values["apoe_e4_carrier"] else "不携带"}；'
             f'血浆p-tau217：{values["ptau217_pg_ml"]:g} pg/mL。',
             '已确认采血时认知未受损，检测采用Fujirebio Lumipulse G1200的RUO version 2。', '',
             '出处：Supplement 1，eTable 7，PDF第14页。', '',
             '| 结局 | 表列绝对风险 | 95%置信区间（原表端点） |', '|---|---:|---|']
    for key, label in RISK_LABELS.items():
        lines.append(f'| {label} | {result[key]}% | {result[key + "_ci_low"]}% 至 {result[key + "_ci_high"]}% |')
    lines += ['', '这是从认知未受损起点到相应年限内曾发生结局的累计概率，已考虑死亡竞争风险。'
              '痴呆为全因痴呆，并非阿尔茨海默病特异诊断；MCI与痴呆风险不能相加。',
              '置信区间表示模型估计的不确定性，不是你个人结局的预测区间。原表“<0.5”表示小于0.5%，不是零；其他数值按原表整百分数精度显示。',
              '绝对风险来自美国明尼苏达州Olmsted County的MCSA人群，尚未按中国人群重新校准。'
              'ADNI只复核相对关联，未验证本表的绝对风险。',
              '仅支持原表列出的年龄和浓度组合，不能把相近测量值改成表列值；本结果不说明应开展无症状人群筛查。']
    if 'targets' in scenarios:
        lines += ['', '## 你指定的浓度情景', '', '此处比较不同基线浓度的表值，不预测改变浓度后的效果。',
                  f'情景浓度：{scenarios["targets"]["values"]["ptau217_pg_ml"]:g} pg/mL。', '',
                  '| 结局 | 情景风险 | 与当前表值的差 |', '|---|---:|---|']
        for key, label in RISK_LABELS.items():
            change = scenarios['targets']['delta_percentage_points'][key]
            shown = '原表仅给界限，无法计算精确差' if change is None else f'{change:+g}个百分点'
            lines.append(f'| {label} | {scenarios["targets"]["outputs"][key]}% | {shown} |')
    return '\n'.join([*lines, '', f'边界: {BOUNDARY}', ''])


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'problems.json', 'levers.json'):
        (args.out / name).unlink(missing_ok=True)
    values, errors = collect(args.measurements, manifest)
    errors += domain_problems(values)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        errors += skillkit.check_scalar(manifest, 'age', age)
        if age is not None and age not in AGES:
            errors.append(problem('age', 'eTable 7仅印出65、75、85岁；不插值，不取整。'))
    except ValueError:
        errors.append(problem('age', '年龄必须是有限数字。', 'parse'))
    if args.sex not in ('female', 'male'):
        errors.append(problem('sex', '请提供论文性别分组female或male。', 'missing' if args.sex is None else 'parse'))
    targets = {}
    if args.targets is not None:
        targets, target_errors = collect(args.targets, manifest, partial=True)
        for key in targets:
            if key != 'ptau217_pg_ml':
                target_errors.append(problem(key, '情景仅接受p-tau217的已印出浓度，不改变年龄、性别、遗传或适用性条件。'))
        target_errors += domain_problems({**values, **targets})
        for p in target_errors:
            p.message_zh = '情景文件：' + p.message_zh
        errors += target_errors
    if errors:
        path = skillkit.write_problems(args.out, errors, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        skillkit.write_result(args.out, manifest, {key: None for key in OUTPUTS})
        return skillkit.EXIT_INPUT_PROBLEM
    result = lookup(age, args.sex, values)
    scenarios = levers(age, args.sex, values, targets, manifest)
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'report.md').write_text(render(age, args.sex, values, result, scenarios), encoding='utf-8')
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
