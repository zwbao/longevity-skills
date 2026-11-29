"""Printed anchors first; the full worked example is a documented discrepancy."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import estimate, levers
from presets import MODELS, INPUT_UNITS

MANIFEST = json.loads((ROOT / 'skill.json').read_text())


@pytest.mark.xfail(strict=True, reason='p.191 prints 9.02 MET; Table 5/Figure 1 coefficients do not reproduce it. Validation remains draft.')
@pytest.mark.parametrize('bmi', [87.7 / (172 / 100)**2, 193 * 703 / 68**2])
def test_printed_worked_example(bmi):
    # p.191: male, age 45, 193 lb (87.7 kg), 68 in (172 cm), HR 72, Level 2; 9.02 METs.
    # Figure 1 footnote prints the imperial BMI factor 703.
    values = dict(age=45, sex=1, bmi_kg_m2=bmi, resting_hr_bpm=72, activity_level=2)
    assert estimate(values, 'nasa')['crf_met'] == pytest.approx(9.02, abs=0.005)


@pytest.mark.parametrize('model,expected', [
    ('nasa', [0.00, 0.32, 1.06, 1.76, 3.03]),
    ('acls', [0.00, 0.81, 1.17, 2.16, 3.05]),
    ('adnfs', [0.00, 0.35, 0.29, 0.64, 1.21]),
])
def test_printed_activity_terms(model, expected):
    # Table 5 dummy terms; Level 1 is the reference (Figure 1 prints 0.00).
    for level, term in enumerate(expected, start=1):
        values = dict(age=45, sex=1, bmi_kg_m2=87.7 / 1.72**2,
                      resting_hr_bpm=72, activity_level=level)
        assert estimate(values, model)['activity_score_met'] == term


def test_manifest_units_and_coefficients():
    assert {i['key']: i['unit'] for i in MANIFEST['inputs']} == INPUT_UNITS
    assert MANIFEST['validation']['status'] == 'draft'
    assert MODELS['nasa']['intercept'] == 18.07  # Table 5 / Figure 1
    assert MODELS['acls']['intercept'] == 18.81  # Table 5
    assert MODELS['adnfs']['intercept'] == 21.41  # Table 5


def run_cli(tmp_path, rows=None, extra=(), age='45', sex='male', out=None):
    path = tmp_path / 'measurements.csv'
    path.write_text(rows if rows is not None else
                    'marker,value,unit\nBMI,29.6,kg/m2\n静息心率,72,bpm\n活动等级,2,score\n')
    out = out or tmp_path / 'out'
    run = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                          '--measurements', str(path), '--age', age, '--sex', sex,
                          '--out', str(out), *extra], capture_output=True, text=True)
    return run, out


def test_normal_result_and_paper_card(tmp_path):
    run, out = run_cli(tmp_path)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['activity_score_met']['value'] == 0.32  # Figure 1, Level 2
    assert result['crf_met']['unit'] == 'MET'
    assert result['vo2max_ml_kg_min']['value'] == pytest.approx(result['crf_met']['value'] * 3.5)
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '暂定' in report and '边界：' in report
    assert '9.02' in report
    assert (out / 'levers.json').exists()


@pytest.mark.parametrize('rows,age,sex', [
    ('marker,value,unit\nBMI,29.6,kg/m2\n静息心率,72,mg/dL\n活动等级,2,score\n', '45', 'male'),
    ('marker,value,unit\nBMI,296,kg/m2\n静息心率,72,bpm\n活动等级,2,score\n', '45', 'male'),
    ('marker,value,unit\nBMI,29.6,kg/m2\n活动等级,2,score\n', '45', 'male'),
    ('marker,value,unit\nBMI,29.6,kg/m2\n静息心率,72,bpm\n活动等级,2.5,score\n', '45', 'male'),
    (None, '19', 'male'), (None, 'NaN', 'male'), (None, 'nonsense', 'male'),
    (None, '45', 'unknown'),
])
def test_invalid_inputs_exit_three(tmp_path, rows, age, sex):
    # Also verifies that failed reruns clear previous results.
    ok, out = run_cli(tmp_path)
    assert ok.returncode == 0
    run, out = run_cli(tmp_path, rows, age=age, sex=sex, out=out)
    assert run.returncode == 3, run.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    report = (out / 'report.md').read_text()
    assert '论文卡片' in report and '这次没有计算' in report
    assert '你的结果' not in report


def test_missing_arguments_and_file(tmp_path):
    out = tmp_path / 'out'
    run = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                          '--out', str(out)], capture_output=True, text=True)
    assert run.returncode == 3
    assert {p['key'] for p in json.loads((out / 'problems.json').read_text())['problems']} >= {'age','sex','resting_hr_bpm'}
    run, out = run_cli(tmp_path, extra=('--targets', str(tmp_path / 'absent.csv')))
    assert run.returncode == 3
    assert not (out / 'result.json').exists()


def test_levers_use_printed_slopes_and_discrete_activity(tmp_path):
    target = tmp_path / 'targets.csv'
    target.write_text('marker,value,unit\nBMI,25,kg/m2\n活动等级,3,score\n')
    run, out = run_cli(tmp_path, extra=('--targets', str(target)))
    assert run.returncode == 0, run.stderr
    data = json.loads((out / 'levers.json').read_text())
    slopes = {i['key']: i for i in data['sensitivity']}
    assert slopes['bmi_kg_m2']['met_per_unit'] == -0.17  # Table 5
    assert slopes['resting_hr_bpm']['met_per_unit'] == -0.03
    assert slopes['age']['met_per_unit'] == -0.10
    assert slopes['sex']['male_minus_female_met'] == 2.77
    assert 'met_per_unit' not in slopes['activity_level']
    activity = next(i for i in data['levers'] if i['key'] == 'activity_level')
    assert activity['crf_met_delta'] == pytest.approx(1.06 - 0.32)  # Table 5
    assert data['targets']['crf_met_delta'] == pytest.approx(sum(i['crf_met_delta'] for i in data['levers']))


@pytest.mark.parametrize('target_rows', [
    'marker,value,unit\nage,50,a\n',
    'marker,value,unit\n活动等级,2.1,score\n',
    'marker,value,unit\nresting_hr_bpm,72,mg/dL\n',
    'marker,value,unit\nBMI,25,kg/m2\nBMI,26,kg/m2\n',
    'marker,value,unit\n',
])
def test_bad_targets_are_not_silently_ignored(tmp_path, target_rows):
    target = tmp_path / 'targets.csv'; target.write_text(target_rows)
    run, out = run_cli(tmp_path, extra=('--targets', str(target)))
    assert run.returncode == 3
    assert not (out / 'result.json').exists()


@pytest.mark.parametrize('model,term', [('nasa', 0.32), ('acls', 0.81), ('adnfs', 0.35)])
def test_models_cli(tmp_path, model, term):
    run, out = run_cli(tmp_path, extra=('--model', model))
    assert run.returncode == 0, run.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['activity_score_met']['value'] == term
    assert result['model']['value'] == model
