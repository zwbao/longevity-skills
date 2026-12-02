"""Expectations transcribed BEFORE implementation from Colcord 2026 Table 2.

Printed examples use the table's categorical inputs (sex and gait/cognition
group), not invented patient measurements. CLI fixtures below are synthetic
engineering checks, separately labelled, and do not validate the fitted model.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Table 2, Demographic-adjusted, Women / Men, IRR (CI).
PRINTED = [
    ('female', 'none', 1.0, None, None),
    ('female', 'slow_gait', 1.33, 1.03, 1.72),
    ('female', 'impaired_cognition', 1.06, 0.83, 1.36),
    ('female', 'both', 1.35, 1.06, 1.73),
    ('male', 'none', 1.0, None, None),
    ('male', 'slow_gait', 1.70, 1.15, 2.50),
    ('male', 'impaired_cognition', 1.75, 1.21, 2.53),
    ('male', 'both', 2.34, 1.66, 3.30),
]


def module(name):
    spec = importlib.util.spec_from_file_location('fall_' + name, ROOT/'scripts'/f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize('sex,group,irr,lower,upper', PRINTED)
def test_printed_table_2(sex, group, irr, lower, upper):
    # Every input here is a printed table heading/row and every output a cell.
    got = module('presets').lookup_group(sex, group)
    assert (got['group_irr'], got['ci_lower'], got['ci_upper']) == (irr, lower, upper)


def csv(value, unit='s', key='walk_4m_time_s'):
    return f'marker,value,unit\n{key},{value},{unit}\n'


def run(tmp_path, text=csv(10), sex='female', cognition='normal', age='93', target=None):
    args = [sys.executable, str(ROOT/'scripts/personal_report.py'), '--out', str(tmp_path/'out')]
    if text is not None:
        p = tmp_path/'input.csv'
        p.write_text(text, encoding='utf-8')
        args += ['--measurements', str(p)]
    for flag, value in [('--sex', sex), ('--cognition', cognition), ('--age', age)]:
        if value is not None:
            args += [flag, value]
    if target is not None:
        p = tmp_path/'target.csv'
        p.write_text(target, encoding='utf-8')
        args += ['--targets', str(p)]
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, tmp_path/'out'


def outputs(out):
    return {k: v['value'] for k, v in json.loads((out/'result.json').read_text())['outputs'].items()}


@pytest.mark.parametrize('sex,group,irr,lower,upper', PRINTED)
def test_cli_routes_to_printed_row(tmp_path, sex, group, irr, lower, upper):
    # Synthetic times select printed categories; these are NOT paper cases.
    slow = group in ('slow_gait', 'both')
    cognition = 'cind' if group in ('impaired_cognition', 'both') else 'normal'
    proc, out = run(tmp_path, csv(10 if slow else 4), sex, cognition)
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert got['gait_cognition_group'] == group
    assert (got['group_irr'], got['ci_lower'], got['ci_upper']) == (irr, lower, upper)
    report = (out/'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的分组')
    assert '边界:' in report and '不是个人跌倒概率' in report


@pytest.mark.parametrize('sex,cutoff', [('female', 0.56), ('male', 0.69)])
def test_strict_printed_cutoffs(sex, cutoff):
    p = module('presets')
    assert p.CUTOFFS[sex] == cutoff
    assert p.classify(cutoff, sex, 'normal') == 'none'
    assert p.classify(cutoff, sex, 'cind') == 'impaired_cognition'
    assert p.classify(cutoff - 0.000001, sex, 'normal') == 'slow_gait'
    assert p.classify(cutoff - 0.000001, sex, 'dementia') == 'both'
    assert p.classify(cutoff + 0.000001, sex, 'dementia') == 'impaired_cognition'


def test_manifest_units_and_conversion(tmp_path):
    m = json.loads((ROOT/'skill.json').read_text())
    p = module('presets')
    spec = m['inputs'][0]
    assert (spec['key'], spec['unit'], spec['range']) == (p.INPUT_KEY, p.INPUT_UNIT, list(p.TIME_RANGE))
    assert spec['accept'] == {'min': 60}
    proc, out = run(tmp_path, csv(0.25, 'min', '四米步行时间'), cognition='dementia')
    assert proc.returncode == 0, proc.stderr
    assert outputs(out)['gait_speed_m_s'] == pytest.approx(4 / 15)
    assert outputs(out)['gait_cognition_group'] == 'both'


@pytest.mark.parametrize('text,sex,cognition,age', [
    (None, 'female', 'normal', '93'),
    ('marker,value,unit\n', 'female', 'normal', '93'),
    (csv(10, 'm/s'), 'female', 'normal', '93'),
    (csv(301), 'female', 'normal', '93'),
    (csv(0), 'female', 'normal', '93'),
    (csv('nan'), 'female', 'normal', '93'),
    (csv('inf'), 'female', 'normal', '93'),
    (csv(10, '', '四米步行时间'), 'female', 'normal', '93'),
    (csv(10), None, 'normal', '93'),
    (csv(10), 'unknown', 'normal', '93'),
    (csv(10), 'female', None, '93'),
    (csv(10), 'female', 'memory_complaint', '93'),
    (csv(10), 'female', 'normal', None),
    (csv(10), 'female', 'normal', '89'),
    (csv(10), 'female', 'normal', '104'),
    (csv(10), 'female', 'normal', 'nan'),
    (csv(10)+'四米步行时间,11,s\n', 'female', 'normal', '93'),
    (csv(10)+'unrecognized,1,s\n', 'female', 'normal', '93'),
])
def test_invalid_inputs_exit_3(tmp_path, text, sex, cognition, age):
    proc, out = run(tmp_path, text, sex, cognition, age)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out/'problems.json').read_text())['problems']
    assert all(v is None for v in outputs(out).values())
    assert not (out/'levers.json').exists()
    report = (out/'report.md').read_text()
    assert '论文卡片' in report and '边界:' in report and '你的分组' not in report


def test_targets_compare_groups_without_causal_claim(tmp_path):
    proc, out = run(tmp_path, csv(10), 'male', 'cind', target=csv(4))
    assert proc.returncode == 0, proc.stderr
    v = json.loads((out/'levers.json').read_text())
    assert v['current']['group_irr'] == 2.34
    assert v['targets']['outputs']['group_irr'] == 1.75
    assert v['levers'][0]['group_irr_delta'] == pytest.approx(1.75 - 2.34)
    assert v['sensitivity'][0]['other_group']['group_irr'] == 1.75
    assert '不是加快步速后的获益预测' in v['note_zh']
    # Reusing an output folder cannot leave a successful stale result behind.
    proc, out = run(tmp_path, csv(10), target=csv(0))
    assert proc.returncode == 3
    assert all(v is None for v in outputs(out).values())
    assert not (out/'levers.json').exists()
    proc, out = run(tmp_path, csv(10))
    assert proc.returncode == 0 and not (out/'problems.json').exists()
