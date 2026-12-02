"""Printed coefficient checks first; no complete patient prediction is printed.

The differences below are the published beta terms, not a published worked
patient example. Consequently scientific validation remains draft.
"""
import json
import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets

M = json.loads((ROOT / 'skill.json').read_text())
BASE = {
    'homebound_code': 0, 'race_code': 0, 'partnered': 0, 'ssi': 0,
    'medicaid': 0, 'network_ge2': 0, 'lives_with_others': 0,
    'cohesion_score': 3, 'adl_help_count': 0, 'comorbidity_count': 0,
    'phq2_score': 0, 'gad2_score': 0, 'food_stamps': 0,
    'housing_insecurity': 0, 'utility_needs': 0, 'medical_bill_difficulty': 0,
}

# Independent transcription: Table 5 p.8 / Appendix Table 8 p.15.
@pytest.mark.parametrize('key,value,beta5,beta8', [
    ('homebound_code', 1, 0.10, 0.08),
    ('homebound_code', 2, -0.01, 0.08),
    ('age', 75, -0.03, -0.11), ('age', 85, -0.25, -0.31),
    ('sex', 1, 0.07, 0.16),
    ('race_code', 1, 0.14, 0.11), ('race_code', 2, 0.11, 0.07),
    ('race_code', 3, 0.15, 0.06),
    ('partnered', 1, -0.05, -0.07), ('ssi', 1, 0.30, 0.18),
    ('medicaid', 1, 0.24, 0.24), ('network_ge2', 1, -0.02, 0.03),
    ('lives_with_others', 1, -0.02, -0.06),
    ('cohesion_score', 4, -0.04, -0.05),
    ('adl_help_count', 1, 0.04, 0.05),
    ('comorbidity_count', 1, -0.08, -0.09),
    ('phq2_score', 3, 0.62, 0.48), ('gad2_score', 3, -0.43, -0.27),
    ('food_stamps', 1, -0.51, -0.38),
    ('housing_insecurity', 1, -0.24, 0.21),
    ('utility_needs', 1, 0.05, -0.29),
    ('medical_bill_difficulty', 1, 0.24, 0.35),
])
def test_printed_coefficient_differences(key, value, beta5, beta8):
    v = {**BASE, 'age': 65, 'sex': 0}
    a, b = report.estimate(v), report.estimate({**v, key: value})
    assert b['hba1c_table5_pct'] - a['hba1c_table5_pct'] == pytest.approx(beta5, abs=1e-12)
    assert b['hba1c_table8_pct'] - a['hba1c_table8_pct'] == pytest.approx(beta8, abs=1e-12)


def test_manifest_constants_units_and_draft():
    assert presets.INTERCEPTS == (7.19, 7.25)
    assert {s['key']: s['unit'] for s in M['inputs']} == presets.INPUT_UNITS
    assert M['validation']['status'] == 'draft'
    assert M['inputs_status'] == 'draft'


def run(tmp_path, changes=None, omit=(), extra=(), unit=None):
    v = {**BASE, **(changes or {})}
    rows = ['marker,value,unit'] + [f"{k},{x},{unit if k == 'cohesion_score' and unit else presets.INPUT_UNITS[k]}" for k,x in v.items() if k not in omit]
    path = tmp_path / 'input.csv'
    path.write_text('\n'.join(rows)+'\n')
    return subprocess.run([sys.executable, str(ROOT/'scripts/personal_report.py'),
        '--measurements', str(path), '--age', '65', '--sex', 'female',
        '--eligible', '1', '--out', str(tmp_path/'out'), *extra], capture_output=True, text=True)


def test_valid_result_uses_printed_equation(tmp_path):
    p = run(tmp_path)
    assert p.returncode == 0, p.stderr
    outputs = json.loads((tmp_path/'out/result.json').read_text())['outputs']
    # Algebraic software check using printed constants, NOT a printed example.
    assert outputs['hba1c_table5_pct']['value'] == pytest.approx(7.19 - 0.04 * 3)
    assert outputs['hba1c_table8_pct']['value'] == pytest.approx(7.25 - 0.05 * 3)
    text = (tmp_path/'out/report.md').read_text()
    assert text.index('论文卡片') < text.index('本次计算')
    assert '边界:' in text and '暂定' in text and '不是干预效果' in text


@pytest.mark.parametrize('changes,omit,extra,unit', [
    ({}, (), (), 'mg/dL'), ({'cohesion_score': 10}, (), (), None),
    ({}, ('phq2_score',), (), None), ({'phq2_score': 1.5}, (), (), None),
    ({'gad2_score': 'nan'}, (), (), None), ({'homebound_code': 3}, (), (), None),
    ({'comorbidity_count': 7}, (), (), None),
    ({}, (), ('--age', '64'), None), ({}, (), ('--age', 'abc'), None),
    ({}, (), ('--sex', 'unknown'), None), ({}, (), ('--eligible', '0'), None),
])
def test_invalid_inputs_exit_three(tmp_path, changes, omit, extra, unit):
    p = run(tmp_path, changes, omit, extra, unit)
    assert p.returncode == 3, p.stderr
    assert (tmp_path/'out/problems.json').exists()
    assert not (tmp_path/'out/levers.json').exists()
    outputs = json.loads((tmp_path/'out/result.json').read_text())['outputs']
    assert all(x['value'] is None for x in outputs.values())
    text = (tmp_path/'out/report.md').read_text()
    assert '论文卡片' in text and '边界:' in text
    assert '模型估计 HbA1c：' not in text


def test_missing_all_arguments(tmp_path):
    p = subprocess.run([sys.executable, str(ROOT/'scripts/personal_report.py'), '--out', str(tmp_path/'out')])
    assert p.returncode == 3
    keys = {x['key'] for x in json.loads((tmp_path/'out/problems.json').read_text())['problems']}
    assert {x['key'] for x in M['inputs']} <= keys


def test_thresholds_and_scenarios(tmp_path):
    path = tmp_path/'targets.csv'
    path.write_text('marker,value,unit\nPHQ-2,3,score\n食物券,1,1\n')
    assert run(tmp_path, extra=('--targets',str(path))).returncode == 0
    p = json.loads((tmp_path/'out/levers.json').read_text())
    by_key = {x['key']: x for x in p['levers']}
    assert by_key['phq2_score']['hba1c_table5_pct_delta'] == pytest.approx(0.62)
    assert by_key['food_stamps']['hba1c_table5_pct_delta'] == pytest.approx(-0.51)
    assert p['targets']['hba1c_table8_pct'] - p['current']['hba1c_table8_pct'] == pytest.approx(0.48 - 0.38)
    assert len(p['sensitivity']) == len(BASE) + 2
    for score in (1, 2):
        assert report.estimate({**BASE, 'age':65, 'sex':0, 'phq2_score':score}) == report.estimate({**BASE, 'age':65, 'sex':0})


@pytest.mark.parametrize('row', ['age,80,a', 'race_code,1,1', 'x,1,1', 'PHQ-2,1.2,score', '食物券,2,1'])
def test_invalid_targets(tmp_path, row):
    path = tmp_path/'targets.csv'
    path.write_text('marker,value,unit\n'+row+'\n')
    assert run(tmp_path, extra=('--targets',str(path))).returncode == 3


def test_stale_outputs_removed(tmp_path):
    assert run(tmp_path).returncode == 0
    assert run(tmp_path, omit=('ssi',)).returncode == 3
    assert not (tmp_path/'out/levers.json').exists()
    assert run(tmp_path).returncode == 0
    assert not (tmp_path/'out/problems.json').exists()
