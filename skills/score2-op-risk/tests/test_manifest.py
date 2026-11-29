"""Printed examples first: Supplementary Methods Table 3, both sexes.

Inputs printed for both: Age = 75; Total cholesterol = 5.5;
HDL cholesterol =1.3; SBP = 140mmHg; Diabetes = No; Smoking = Yes.
Printed original risks: female = 0.2442 = 24.4%; male = 0.2966 = 29.7%.
Printed low-region results: female = 0.1397 = 14%; male = 0.1930 = 19.3%.
The final two results contradict Methods Table 1, so overall validation is draft.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import compute

EXAMPLE = dict(sbp_mmhg=140, tc_mmol_l=5.5, hdl_mmol_l=1.3,
               current_smoking=1, diabetes=0, prior_cvd=0)


@pytest.mark.parametrize('sex,expected', [('female', 24.4), ('male', 29.7)])
def test_printed_original_risk(sex, expected):
    # One decimal percentage rounding; do not replace expected with calculator output.
    assert compute(EXAMPLE, 75, sex, 'low')['original_risk_10y_pct'] == pytest.approx(expected, abs=0.05)


@pytest.mark.xfail(strict=True, reason='Published Methods Table 1 calibration contradicts Table 3; validation must remain draft')
@pytest.mark.parametrize('sex,expected', [('female', 14), ('male', 19.3)])
def test_printed_calibrated_risk_unresolved(sex, expected):
    # 2% relative tolerance still fails; do not silently substitute Table 3 scales.
    assert compute(EXAMPLE, 75, sex, 'low')['risk_10y_pct'] == pytest.approx(expected, rel=0.02)

from presets import MEASUREMENTS, MODIFIABLE
from personal_report import resolve_country, levers


def manifest():
    return json.loads((ROOT / 'skill.json').read_text())


def csv_text(values=None):
    values = EXAMPLE if values is None else values
    units = {key: unit for key, _, unit in MEASUREMENTS}
    return 'marker,value,unit\n' + ''.join(f'{k},{v},{units[k]}\n' for k, v in values.items())


def cli(tmp_path, text=None, args=None, targets=None):
    path = tmp_path / 'measurements.csv'
    path.write_text(csv_text() if text is None else text)
    cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--measurements', str(path),
           '--age', '75', '--sex', 'female', '--country', 'United Kingdom', '--out', str(tmp_path / 'out')]
    if args:
        cmd += args
    if targets is not None:
        target_path = tmp_path / 'targets.csv'
        target_path.write_text(targets)
        cmd += ['--targets', str(target_path)]
    return subprocess.run(cmd, capture_output=True, text=True)


def result_values(tmp_path):
    payload = json.loads((tmp_path / 'out/result.json').read_text())
    return {key: item['value'] for key, item in payload['outputs'].items()}


def test_manifest_keys_and_units():
    m = manifest()
    assert {s['key']: s['unit'] for s in m['inputs'] if s['from'] == 'measurements'} == {
        key: unit for key, _, unit in MEASUREMENTS}
    assert m['validation']['status'] == 'draft'
    assert m['entry']['targets_flag'] == '--targets'
    assert m['entry']['levers_json'] is True


def test_cli_printed_original_value_and_report(tmp_path):
    assert cli(tmp_path).returncode == 0
    result = result_values(tmp_path)
    assert result['original_risk_10y_pct'] == pytest.approx(24.4, abs=0.05)
    assert result['validation_status'] == 'draft'
    assert result['risk_region'] == 'low'
    report = (tmp_path / 'out/report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的结果')
    assert '边界:' in report and '暂定' in report and '不能据此开始、停用或调整药物' in report
    assert (tmp_path / 'out/levers.json').exists()


def test_unit_conversion_matches_printed_example(tmp_path):
    text = csv_text().replace('tc_mmol_l,5.5,mmol/L', f'TC,{5.5 * 386.65 / 10},mg/dL')
    text = text.replace('hdl_mmol_l,1.3,mmol/L', f'HDL-C,{1.3 * 386.65 / 10},mg/dL')
    text = text.replace('sbp_mmhg,140,mmHg', f'SBP,{140 / 7.500617},kPa')
    assert cli(tmp_path, text).returncode == 0
    assert result_values(tmp_path)['original_risk_10y_pct'] == pytest.approx(24.4, abs=0.05)


@pytest.mark.parametrize('text,args', [
    (csv_text().replace('mmol/L', 'g/dL'), []),
    (csv_text().replace('sbp_mmhg,140', 'sbp_mmhg,400'), []),
    (csv_text().replace('hdl_mmol_l,1.3,mmol/L\n', ''), []),
    (csv_text().replace('hdl_mmol_l,1.3', 'hdl_mmol_l,nan'), []),
    (csv_text().replace('current_smoking,1,1', 'current_smoking,0.5,1'), []),
    (csv_text().replace('prior_cvd,0,1', 'prior_cvd,1,1'), []),
    (csv_text().replace('tc_mmol_l,5.5', 'tc_mmol_l,1.2'), []),
    (csv_text().replace('tc_mmol_l,5.5,mmol/L', 'TC,5.5,'), []),
    (csv_text() + 'SBP,150,mmHg\n', []),
    (csv_text(), ['--country', 'China']),
    (csv_text(), ['--age', '69']),
    (csv_text(), ['--age', '90']),
    (csv_text(), ['--age', 'unknown']),
    (csv_text(), ['--age', 'nan']),
    (csv_text(), ['--sex', 'unknown']),
    (csv_text(), ['--country', '']),
])
def test_input_problems_exit_three_and_clear_stale_results(tmp_path, text, args):
    assert cli(tmp_path).returncode == 0
    run = cli(tmp_path, text, args)
    assert run.returncode == 3, run.stderr
    assert json.loads((tmp_path / 'out/problems.json').read_text())['problems']
    assert all(v is None for v in result_values(tmp_path).values())
    assert not (tmp_path / 'out/levers.json').exists()
    report = (tmp_path / 'out/report.md').read_text()
    assert '## 你的结果' not in report
    assert '## 论文卡片' in report and '边界:' in report


@pytest.mark.parametrize('targets', [
    'marker,value,unit\nSBP,130,g/dL\n',
    'marker,value,unit\nSBP,400,mmHg\n',
    'marker,value,unit\nHDL-C,6,mmol/L\n',
    'marker,value,unit\nTC,1.2,mmol/L\n',
    'marker,value,unit\ncurrent_smoking,0.5,1\n',
    'marker,value,unit\nage,70,a\n',
    'marker,value,unit\ndiabetes,0,1\n',
    'marker,value,unit\n',
])
def test_invalid_targets_do_not_publish_predictions(tmp_path, targets):
    run = cli(tmp_path, targets=targets)
    assert run.returncode == 3, run.stderr
    assert all(v is None for v in result_values(tmp_path).values())
    assert not (tmp_path / 'out/levers.json').exists()


def test_targets_are_separate_from_baseline_and_each_other(tmp_path):
    assert cli(tmp_path, targets='marker,value,unit\nSBP,130,mmHg\ncurrent_smoking,0,1\n').returncode == 0
    baseline = result_values(tmp_path)
    assert baseline['original_risk_10y_pct'] == pytest.approx(24.4, abs=0.05)
    scenarios = json.loads((tmp_path / 'out/levers.json').read_text())
    assert scenarios['schema'] == 'longevity-levers/1'
    assert scenarios['validation_status'] == 'draft'
    assert len(scenarios['sensitivity']) == len(MODIFIABLE)
    for item in scenarios['levers']:
        moved = dict(EXAMPLE, **{item['key']: item['to']})
        expected = compute(moved, 75, 'female', 'low')['risk_10y_pct']
        assert item['risk_10y_pct'] == pytest.approx(expected)
        assert item['risk_delta_pp'] == pytest.approx(expected - baseline['risk_10y_pct'])
    # Metamorphic check of wiring, not a claim of paper-example reproduction.
    combined = compute(dict(EXAMPLE, sbp_mmhg=130, current_smoking=0), 75, 'female', 'low')['risk_10y_pct']
    assert scenarios['targets']['risk_10y_pct'] == pytest.approx(combined)
    assert '不是干预的因果效应' in scenarios['note_zh']


@pytest.mark.parametrize('sex', ['male', 'female'])
@pytest.mark.parametrize('region', ['low', 'moderate', 'high', 'very_high'])
def test_regions_binary_history_and_sensitivity(sex, region):
    # Numerical consistency checks; these expected identities are not paper examples.
    v = dict(EXAMPLE, diabetes=1)
    r = compute(v, 75, sex, region)
    assert 0 < r['risk_10y_pct'] < 100
    assert r['original_risk_10y_pct'] > compute(EXAMPLE, 75, sex, region)['original_risk_10y_pct']
    s = levers(v, 75, sex, region, {}, manifest())
    for item in s['sensitivity']:
        if item['kind'] == 'derivative':
            key = item['key']; step = 1e-5
            hi = compute(dict(v, **{key: v[key]+step}), 75, sex, region)['risk_10y_pct']
            lo = compute(dict(v, **{key: v[key]-step}), 75, sex, region)['risk_10y_pct']
            assert item['per_unit'] == pytest.approx((hi-lo)/(2*step), rel=1e-6)


def test_country_groups_are_published_not_inferred():
    assert resolve_country('英国') == ('United Kingdom', 'low')
    assert resolve_country('USA') == ('USA', 'moderate')
    assert resolve_country('波兰') == ('Poland', 'high')
    assert resolve_country('Egypt') == ('Egypt', 'very_high')
    assert resolve_country('中国') == (None, None)


def test_missing_arguments_and_unreadable_file(tmp_path):
    cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--out', str(tmp_path / 'out')]
    assert subprocess.run(cmd, capture_output=True).returncode == 3
    keys = {p['key'] for p in json.loads((tmp_path / 'out/problems.json').read_text())['problems']}
    assert {'age', 'sex', 'country', 'sbp_mmhg', 'tc_mmol_l', 'hdl_mmol_l', 'current_smoking', 'diabetes', 'prior_cvd'} <= keys
    cmd += ['--measurements', str(tmp_path / 'absent.csv')]
    assert subprocess.run(cmd, capture_output=True).returncode == 3
