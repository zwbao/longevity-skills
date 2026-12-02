"""Tests written before implementation; printed per-term values, not fitted outputs.

Source: Walts et al. Table 1 (thresholds and footnote a: high risk=1,
low risk=0); Table 2 explicitly prints Low score (<3), High score (3+).
There is no printed complete individual's inputs/total. Synthetic CLI fixtures
check composition only and do not establish reproduction of the study score.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / 'skill.json').read_text())
# Table 1 printed cutpoints, in Table 1 units (HbA1c uses its printed 6.5%).
PRINTED_CUTPOINTS = {
    'sbp_mmhg': 140, 'dbp_mmhg': 90, 'hba1c_pct': 6.5,
    'crp_mg_dl': 1, 'bmi_kg_m2': 25, 'tc_mg_dl': 200,
}


@pytest.mark.parametrize('key,cutpoint', PRINTED_CUTPOINTS.items())
def test_table1_printed_per_term_scores(key, cutpoint):
    # >= at the printed boundary: high-risk = 1, below it low-risk = 0.
    assert report.marker_point(key, cutpoint) == 1
    assert report.marker_point(key, math.nextafter(cutpoint, -math.inf)) == 0


def test_table2_printed_high_load_boundary():
    assert report.classify(3) == '高负荷'
    assert report.classify(math.nextafter(3, -math.inf)) == '未达高负荷分界'


def test_manifest_units_and_cutpoints():
    assert {x['key']: x['unit'] for x in MANIFEST['inputs']
            if x['from'] == 'measurements'} == presets.INPUT_UNITS
    assert presets.CUTPOINTS == PRINTED_CUTPOINTS
    assert MANIFEST['validation']['status'] == 'draft'


def run(tmp_path, changes=None, extra=None):
    rows = {key: [value, presets.INPUT_UNITS[key]]
            for key, value in PRINTED_CUTPOINTS.items()}
    for key, row in (changes or {}).items():
        if row is None:
            rows.pop(key, None)
        else:
            rows[key] = row
    path = tmp_path / 'measurements.csv'
    path.write_text('marker,value,unit\n' + ''.join(
        f'{key},{value},{unit}\n' for key, (value, unit) in rows.items()))
    return subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(path), '--age', '56',
                           '--out', str(tmp_path / 'out')] + (extra or []),
                          capture_output=True, text=True)


def output(tmp_path):
    return {k: v['value'] for k, v in json.loads(
        (tmp_path / 'out/result.json').read_text())['outputs'].items()}


def test_cli_printed_component_points_and_composition(tmp_path):
    assert run(tmp_path).returncode == 0
    data = output(tmp_path)
    for key in presets.COMPONENT_LABELS:
        assert data[key] == 1  # Table 1 high-risk point, at each printed boundary.
    # Composition invariant, not a claim of a printed individual total.
    assert data['allostatic_load_score'] == sum(data[k] for k in presets.COMPONENT_LABELS)
    text = (tmp_path / 'out/report.md').read_text()
    assert text.index('论文卡片') < text.index('你的评分')
    assert '10.1007/s11357-026-02451-0' in text
    assert '边界:' in text and presets.BOUNDARY in text
    assert '仍在验证' in text


def test_blood_pressure_counts_once(tmp_path):
    for change in ({}, {'sbp_mmhg': [135.46, 'mmHg']},
                   {'dbp_mmhg': [80.99, 'mmHg']}):
        # Below-threshold values are sample means printed in Table 1.
        assert run(tmp_path, change).returncode == 0
        assert output(tmp_path)['blood_pressure_point'] == 1
    assert run(tmp_path, {'sbp_mmhg': [135.46, 'mmHg'],
                          'dbp_mmhg': [80.99, 'mmHg']}).returncode == 0
    assert output(tmp_path)['blood_pressure_point'] == 0


@pytest.mark.parametrize('changes,extra', [
    ({'crp_mg_dl': [1, 'mmol/L']}, []),
    ({'bmi_kg_m2': [250, 'kg/m^2']}, []),
    ({'dbp_mmhg': None}, []),
    ({'tc_mg_dl': ['NaN', 'mg/dL']}, []),
    ({'hba1c_pct': [48, 'mmol/mol']}, []),
    ({'crp_mg_dl': None, 'CRP': [1, '']}, []),
    ({'crp_mg_dl': [1, 'mg/dL'], 'C反应蛋白': [2, 'mg/dL']}, []),
    ({}, ['--age', 'bad']),
    ({}, ['--age', '150']),
    ({}, ['--sex', 'bad']),
])
def test_bad_input_exits_three_without_score(tmp_path, changes, extra):
    proc = run(tmp_path, changes, extra)
    assert proc.returncode == 3, proc.stderr
    assert (tmp_path / 'out/problems.json').exists()
    assert all(v is None for v in output(tmp_path).values())
    assert not (tmp_path / 'out/levers.json').exists()
    text = (tmp_path / 'out/report.md').read_text()
    assert '论文卡片' in text and presets.BOUNDARY in text
    assert '你的评分' not in text


def test_aliases_and_exact_unit_factors(tmp_path):
    changes = {'crp_mg_dl': None, 'C反应蛋白': [10, 'mg/L'],
               'tc_mg_dl': None, 'TC': [2000, 'mg/L']}
    assert run(tmp_path, changes).returncode == 0
    assert output(tmp_path)['crp_point'] == 1
    assert output(tmp_path)['cholesterol_point'] == 1


def test_targets_and_discontinuous_sensitivity(tmp_path):
    target = tmp_path / 'targets.csv'
    # Table 1 sample mean, below its printed cholesterol cutpoint.
    target.write_text('marker,value,unit\n总胆固醇,193.39,mg/dL\n')
    assert run(tmp_path, extra=['--targets', str(target)]).returncode == 0
    data = json.loads((tmp_path / 'out/levers.json').read_text())
    assert data['schema'] == 'longevity-levers/1'
    assert data['current']['cholesterol_point'] == 1
    assert data['targets']['cholesterol_point'] == 0
    assert data['levers'][0]['allostatic_load_score_delta'] == (
        data['targets']['allostatic_load_score'] - data['current']['allostatic_load_score'])
    assert all(x['score_per_unit'] is None for x in data['sensitivity'])
    assert len(data['sensitivity']) == len(PRINTED_CUTPOINTS)
    assert '不是' in data['note_zh']


def test_bad_target_and_stale_outputs(tmp_path):
    assert run(tmp_path).returncode == 0
    target = tmp_path / 'targets.csv'
    target.write_text('marker,value,unit\nHbA1c,48,mmol/mol\n')
    assert run(tmp_path, extra=['--targets', str(target)]).returncode == 3
    assert all(v is None for v in output(tmp_path).values())
    assert not (tmp_path / 'out/levers.json').exists()
    target.write_text('marker,value,unit\n未知项目,3,score\n')
    assert run(tmp_path, extra=['--targets', str(target)]).returncode == 3


def test_missing_arguments_produce_problems(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--out', str(tmp_path / 'out')], capture_output=True)
    assert proc.returncode == 3
    problems = json.loads((tmp_path / 'out/problems.json').read_text())['problems']
    assert {p['key'] for p in problems} >= set(PRINTED_CUTPOINTS) | {'age'}
