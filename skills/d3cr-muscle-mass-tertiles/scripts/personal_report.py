"""Offline classification of measured D3Cr muscle mass, never a dilution assay calculator."""
import argparse
import csv
import io
import json
from decimal import Decimal
from pathlib import Path
import skillkit
from paper_card import lines as paper_card_lines
from presets import (ABSOLUTE_CUTPOINTS, RELATIVE_CUTPOINTS, AGE_RANGE,
                     INPUT_UNITS, TITLE, BOUNDARY, SCENARIO_NOTE)


def classify_absolute(value):
    return 1 + sum(Decimal(str(value)) >= x for x in ABSOLUTE_CUTPOINTS)


def classify_relative(value):
    return 1 + sum(Decimal(str(value)) >= x for x in RELATIVE_CUTPOINTS)


def compute(values):
    mass, weight = (Decimal(str(values[k])) for k in INPUT_UNITS)
    ratio = mass / weight
    return {'absolute_tertile': classify_absolute(mass),
            'relative_tertile': 1 + sum(mass >= c * weight for c in RELATIVE_CUTPOINTS),
            'relative_muscle_mass_ratio': float(ratio),
            'relative_muscle_mass_percent': float(ratio * 100)}


def problem(key, message, kind='invalid'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest):
    try:
        if path is not None:
            text = path.read_text(encoding='utf-8-sig')
            delimiter = '\t' if text[:2048].count('\t') > text[:2048].count(',') else ','
            if any(None in row for row in csv.DictReader(io.StringIO(text), delimiter=delimiter)):
                return {}, [problem('file', '单元格数超过表头，请检查分隔符。')]
        data = skillkit.collect_file(path, manifest)
        issues = list(data.problems)
        issues.extend(problem('file', f'未识别项目「{name}」，请确认测量名称；DXA、BIA 肌量不可替代 D3Cr。') for name in data.unmatched)
        return data.values, issues
    except (OSError, ValueError, UnicodeError, csv.Error, AttributeError, TypeError) as exc:
        return {}, [problem('file', f'无法读取测量文件：{exc}')]


def fail(out, manifest, issues):
    p = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    first, rest = p.read_text().split('\n', 1)
    p.write_text(first + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + rest)
    skillkit.write_result(out, manifest, {x['key']:None for x in manifest['outputs']})
    return skillkit.EXIT_INPUT_PROBLEM


def levers(values, targets):
    current = compute(values)
    mass, weight = (values[k] for k in INPUT_UNITS)
    payload = {'schema':'longevity-levers/1', 'model':'d3cr-muscle-mass-tertiles',
               'model_zh':TITLE, 'current':current, 'note_zh':SCENARIO_NOTE,
               'sensitivity':[], 'levers':[]}
    for key, slope in zip(INPUT_UNITS, (1/weight, -mass/weight**2)):
        payload['sensitivity'].append({'key':key, 'unit':'kg', 'value':values[key],
            'relative_muscle_mass_ratio_per_unit':slope,
            'note_zh':'比值的局部算术导数；分档为阶梯函数，切点处无导数。'})
    for key, value in targets.items():
        result=compute({**values, key:value})
        payload['levers'].append({'key':key, 'unit':'kg', 'from':values[key], 'to':value,
            **result, 'relative_muscle_mass_ratio_delta':result['relative_muscle_mass_ratio']-current['relative_muscle_mass_ratio']})
    if targets:
        result=compute({**values, **targets})
        payload['targets']={'values':targets, **result,
            'relative_muscle_mass_ratio_delta':result['relative_muscle_mass_ratio']-current['relative_muscle_mass_ratio']}
    return payload


def main(argv=None):
    p=argparse.ArgumentParser(description=TITLE)
    p.add_argument('--measurements', type=Path)
    p.add_argument('--age')
    p.add_argument('--sex')
    p.add_argument('--postmenopausal', help='yes/no；必须确认绝经后状态')
    p.add_argument('--targets', type=Path)
    p.add_argument('--out', type=Path, default=Path('out'))
    a=p.parse_args(argv)
    m=skillkit.load_manifest(__file__)
    a.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md','result.json','problems.json','levers.json'):
        (a.out/name).unlink(missing_ok=True)
    values, issues=collect(a.measurements,m)
    age=None
    try:
        age=skillkit.parse_number(a.age) if a.age is not None else None
        issues.extend(skillkit.check_scalar(m,'age',age))
    except (TypeError,ValueError):
        issues.append(problem('age','请提供有限数值年龄，单位为岁。'))
    if a.sex not in ('female','女'):
        issues.append(problem('sex','本方法仅对女性提供研究分档；请提供 female 或女。','missing' if a.sex is None else 'invalid'))
    if a.postmenopausal not in ('yes','是'):
        issues.append(problem('postmenopausal','请确认绝经后状态（yes 或是）；未绝经或未知时不分档。','missing' if a.postmenopausal is None else 'invalid'))
    targets={}
    if a.targets:
        tm={**m,'inputs':[{**x,'required':False} for x in m['inputs']]}
        targets, extra=collect(a.targets,tm); issues.extend(extra)
        if not targets and not extra:
            issues.append(problem('targets','目标文件没有可用测量值。','missing'))
    for label, v in [('测量',values),('目标情景',{**values,**targets})] if targets else [('测量',values)]:
        if all(k in v for k in INPUT_UNITS) and v['d3cr_muscle_mass_kg'] >= v['body_weight_kg']:
            issues.append(problem('d3cr_muscle_mass_kg',f'{label}的肌量必须小于总体重，请核对数值与单位。'))
    if issues:
        return fail(a.out,m,issues)
    result=compute(values)
    skillkit.write_result(a.out,m,result)
    scenario=levers(values,targets)
    (a.out/'levers.json').write_text(json.dumps(scenario,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    labels={1:'较低组',2:'中间组',3:'较高组'}
    low,high=ABSOLUTE_CUTPOINTS
    rlow,rhigh=RELATIVE_CUTPOINTS
    lines=[f'# {TITLE}','',*paper_card_lines(),'', '## 你的结果','',
        f"D3Cr 检测肌量：{values['d3cr_muscle_mass_kg']:g} kg；体重：{values['body_weight_kg']:g} kg。",
        f"绝对肌量：T{result['absolute_tertile']}（{labels[result['absolute_tertile']]}）。",
        f"相对肌量（D3Cr 肌量÷体重）：{result['relative_muscle_mass_ratio']:.6g}，即 {result['relative_muscle_mass_percent']:.6g}%；T{result['relative_tertile']}（{labels[result['relative_tertile']]}）。",
        f'绝对肌量界值（kg）：T1 <{low}；T2 ≥{low} 且 <{high}；T3 ≥{high}。',
        f'相对肌量界值：T1 <{rlow}；T2 ≥{rlow} 且 <{rhigh}；T3 ≥{rhigh}。',
        '先按未作显示舍入的输入分档；两种分档独立，不合并成总分。',
        f'年龄：{age:g} 岁；女性，已确认绝经后。', '',
        '这些界值来自美国 WHI 高龄女性样本的三分位数，不是临床诊断阈值，也不是你在当前当地人群的百分位。',
        '仅接受 D3Cr 稀释法报告上的肌量；不把 DXA 瘦体重、BIA 肌量、肌酐或尿液同位素浓度当作此输入。']
    if not AGE_RANGE[0] <= age <= AGE_RANGE[1]:
        lines.append(f'超出研究年龄范围（{AGE_RANGE[0]}–{AGE_RANGE[1]} 岁）：仅作与原队列界值的数值比较，适用性未验证。')
    if targets:
        lines.extend(['','## 你指定的测量情景','',
            f"相对肌量 {scenario['targets']['relative_muscle_mass_percent']:.6g}%；绝对肌量 T{scenario['targets']['absolute_tertile']}；相对肌量 T{scenario['targets']['relative_tertile']}。",SCENARIO_NOTE])
    lines.extend(['',f'边界: {BOUNDARY}',''])
    (a.out/'report.md').write_text('\n'.join(lines),encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
