"""Printed expected values: Kivipelto et al. 2006, Tables 2–4."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate, risk_percent
from presets import INPUT_UNITS


def test_table4_printed_examples():
    # Table 4 columns: low (both models), intermediate (both), high (both).
    # score=0 score=0 score=10 score=10 score=15 score=18
    # Risk of dementia 0·13% 0·09% 6·91% 4·06% 35·55% 48·93%
    # Inputs below instantiate the printed intervals, not unprinted patients.
    profiles = [
        dict(age=46, education_years=10, sex='female', sbp_mmhg=140,
             bmi_kg_m2=30, total_cholesterol_mmol_l=6.5, active_binary=1, apoe4_binary=0),
        dict(age=47, education_years=7, sex='female', sbp_mmhg=141,
             bmi_kg_m2=30, total_cholesterol_mmol_l=6.6, active_binary=0, apoe4_binary=0),
        dict(age=54, education_years=6, sex='male', sbp_mmhg=141,
             bmi_kg_m2=31, total_cholesterol_mmol_l=6.6, active_binary=0, apoe4_binary=1),
    ]
    expected = [(0, 0.13, 0, 0.09), (10, 6.91, 10, 4.06), (15, 35.55, 18, 48.93)]
    for values, (s1, p1, s2, p2) in zip(profiles, expected):
        for model, score, risk in [('basic', s1, p1), ('apoe', s2, p2)]:
            result = calculate(values, model)
            assert result['caide_score'] == score
            assert result['risk_20y_pct'] == pytest.approx(risk, abs=0.005)


def test_table2_cutoffs_and_model_specific_weights():
    base = dict(age=46, education_years=10, sex='female', sbp_mmhg=140,
                bmi_kg_m2=30, total_cholesterol_mmol_l=6.5, active_binary=1, apoe4_binary=0)
    # Table 2 prints strict > for all three measured cutoffs.
    cases = [('age', 47, 3, 3), ('age', 53, 3, 3), ('age', 54, 4, 5),
             ('education_years', 9, 2, 3), ('education_years', 7, 2, 3),
             ('education_years', 6, 3, 4), ('sex', 'male', 1, 1),
             ('sbp_mmhg', 141, 2, 2), ('bmi_kg_m2', 31, 2, 2),
             ('total_cholesterol_mmol_l', 6.6, 2, 1),
             ('active_binary', 0, 1, 1), ('apoe4_binary', 1, 0, 2)]
    for key, value, s1, s2 in cases:
        for model, expected in [('basic', s1), ('apoe', s2)]:
            assert calculate(base | {key: value}, model)['caide_score'] == expected


def test_table3_category_lookup():
    from personal_report import category
    for model, cases in [('basic', [(0,5,1.0),(6,7,1.9),(8,9,4.2),(10,11,7.4),(12,15,16.4)]),
                         ('apoe', [(0,5,0.3),(6,8,1.7),(9,10,4.6),(11,12,4.4),(13,18,16.3)])]:
        for low, high, expected in cases:
            assert category(low, model)[1] == expected
            assert category(high, model)[1] == expected


def test_manifest_units():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s.get('unit', '') for s in manifest['inputs']} == INPUT_UNITS


def run_cli(tmp_path, updates=None, omit=(), extra=(), age='47', sex='female', model='basic', targets=None):
    values = dict(education_years=7, sbp_mmhg=141, bmi_kg_m2=30,
                  total_cholesterol_mmol_l=6.6, active_binary=0)
    values.update(updates or {})
    source = tmp_path / 'measurements.csv'
    with source.open('w') as f:
        w = csv.writer(f)
        w.writerow(['marker', 'value', 'unit'])
        for key, value in values.items():
            if key not in omit:
                w.writerow([key, *(value if isinstance(value, tuple) else (value, INPUT_UNITS[key]))])
        w.writerows(extra)
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--measurements', str(source),
            '--out', str(out), '--model', model]
    if age is not None:
        args += ['--age', age]
    if sex is not None:
        args += ['--sex', sex]
    if targets is not None:
        target_file = tmp_path / 'targets.csv'
        target_file.write_text('marker,value,unit\n' + targets)
        args += ['--targets', str(target_file)]
    return subprocess.run(args, capture_output=True, text=True), out


def test_report_result_and_targets(tmp_path):
    proc, out = run_cli(tmp_path, targets='SBP,140,mmHg\n')
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['caide_score']['value'] == 10
    assert result['risk_20y_pct']['value'] == pytest.approx(6.91, abs=0.005)
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '边界:' in report and '不能据此开始或停止用药' in report
    lever = json.loads((out / 'levers.json').read_text())
    # Table 2 SBP >140 -> 2; <=140 -> 0: single target removes 2 points.
    assert lever['levers'][0]['caide_score_delta'] == -2
    assert lever['targets']['caide_score'] == result['caide_score']['value'] - 2
    assert len(lever['sensitivity']) == 7


@pytest.mark.parametrize('kwargs', [
    {'updates': {'sbp_mmhg': (140, 'mg/dL')}},
    {'updates': {'sbp_mmhg': 500}},
    {'updates': {'total_cholesterol_mmol_l': 'nan'}},
    {'updates': {'active_binary': 0.5}},
    {'updates': {'education_years': 7.5}},
    {'updates': {'apoe4_binary': 2}},
    {'omit': ('total_cholesterol_mmol_l',)},
    {'extra': [('unknown', 1, '1')]},
    {'extra': [('SBP', 140, 'mmHg')]},
    {'age': None}, {'sex': None}, {'age': 'nan'}, {'age': '65'},
    {'age': '47.5'}, {'sex': 'unknown'}, {'model': 'apoe'},
    {'targets': 'education_years,10,a\n'},
    {'targets': 'SBP,140,kg\n'},
    {'targets': 'active_binary,0.5,1\n'},
])
def test_bad_inputs_exit3_and_clear_stale(tmp_path, kwargs):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, **kwargs)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and '边界:' in report
    assert '你的结果' not in report


def test_aliases_units_and_apoe(tmp_path):
    proc, out = run_cli(tmp_path, omit=('total_cholesterol_mmol_l', 'sbp_mmhg'),
        extra=[('总胆固醇', 6.6 / (10 / 386.65), 'mg/dL'),
               ('收缩压', 141 / 7.500617, 'kPa'), ('APOE ε4 carrier', 0, '1')],
        model='apoe', sex='女')
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['caide_score']['value'] == 10
    assert result['risk_20y_pct']['value'] == pytest.approx(4.06, abs=0.005)


def test_missing_file_exit3(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'absent.csv'), '--out', str(out)])
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
