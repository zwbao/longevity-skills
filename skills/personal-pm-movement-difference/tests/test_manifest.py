"""Expected values transcribed before implementation from Results and Table 2.

Printed inputs: usual PM 5.0; higher PM2.5 7.6, PM10 7.8 µg/m³.
Table S1 is already IQR-scaled. Table 2 steps are -483 and -412.
PM10 MVPA (-2 in Table 2) cannot be reproduced with rounded S1 (-2, 1);
that discrepancy is documented, never repaired by fitting a coefficient.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate
import presets


def test_printed_pm25_example():
    result = calculate(7.6, 5.0, 'pm25')
    assert result['step_difference'] == pytest.approx(-483, abs=0.5)
    assert result['mvpa_difference_min'] == pytest.approx(-3, abs=0.5)
    assert result['lpa_difference_min'] == pytest.approx(-8, abs=0.5)
    assert result['sedentary_difference_min'] == pytest.approx(6, abs=0.5)


def test_printed_pm10_steps_example():
    result = calculate(7.8, 5.0, 'pm10')
    assert result['step_difference'] == pytest.approx(-412, abs=0.5)
    assert result['lpa_difference_min'] == pytest.approx(-8, abs=0.5)
    assert result['sedentary_difference_min'] == pytest.approx(8, abs=0.5)


def run(tmp_path, rows, targets=None, extra=()):
    inp = tmp_path / 'input.csv'
    inp.write_text('marker,value,unit\n' + rows, encoding='utf-8')
    out = tmp_path / 'out'
    cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--measurements', str(inp),
           '--age', '66', '--out', str(out), *extra]
    if targets is not None:
        path = tmp_path / 'target.csv'
        path.write_text('marker,value,unit\n' + targets)
        cmd += ['--targets', str(path)]
    return subprocess.run(cmd, capture_output=True, text=True), out


VALID = 'daily_pm_ng_l,7.6,ng/L\nusual_pm_ng_l,5.0,ng/L\n'


def test_manifest_units_and_constants():
    m = json.loads((ROOT / 'skill.json').read_text())
    measurements = [x for x in m['inputs'] if x['from'] == 'measurements']
    assert {x['key'] for x in measurements} == set(presets.INPUT_KEYS)
    for x in measurements:
        assert x['unit'] == presets.INPUT_UNIT
        assert x['range'] == list(presets.INPUT_RANGE)
        assert x['accept']['ug/L'] == 1000
    assert m['validation']['status'] == 'draft'
    assert m['validation']['gap_zh'].startswith('预印本，未经同行评审')
    # Verbatim Supplementary Table S1 terms; no fitted replacements.
    assert presets.COEFFICIENTS['pm10']['mvpa_difference_min'] == (-2, 1)
    assert presets.COEFFICIENTS['pm25']['step_difference'] == (-580, 97)


def test_cli_printed_example_and_target(tmp_path):
    proc, out = run(tmp_path, VALID, 'daily_pm_ng_l,5.0,ng/L\n')
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['step_difference']['value'] == pytest.approx(-483, abs=0.5)
    lever = json.loads((out / 'levers.json').read_text())
    assert lever['targets']['outputs']['step_difference'] == pytest.approx(0)
    assert lever['levers'][0]['change']['step_difference'] == pytest.approx(483, abs=0.5)
    assert len(lever['sensitivity']) == 2
    report = (out / 'report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的结果')
    assert '边界:' in report and '预印本，未经同行评审' in report
    assert '目标情景' in report and '置信区间' in report


def test_units_and_chinese_aliases(tmp_path):
    proc, out = run(tmp_path, '当天个人颗粒物日均暴露,0.0076,ug/L\n本人同期平均颗粒物暴露,0.005,ug/L\n')
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['step_difference']['value'] == pytest.approx(-483, abs=0.5)


@pytest.mark.parametrize('rows', [
    'daily_pm_ng_l,7.6,ppm\nusual_pm_ng_l,5,ng/L\n',
    'daily_pm_ng_l,-1,ng/L\nusual_pm_ng_l,5,ng/L\n',
    'daily_pm_ng_l,1001,ng/L\nusual_pm_ng_l,5,ng/L\n',
    'daily_pm_ng_l,nan,ng/L\nusual_pm_ng_l,5,ng/L\n',
    'daily_pm_ng_l,7.6,ng/L\n', '',
    'AQI,7.6,ng/L\nusual_pm_ng_l,5,ng/L\n',
    '当天个人颗粒物日均暴露,7.6,\nusual_pm_ng_l,5,ng/L\n'])
def test_bad_input_exits_three(tmp_path, rows):
    proc, out = run(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert all(x['value'] is None for x in json.loads((out / 'result.json').read_text())['outputs'].values())
    assert not (out / 'levers.json').exists()
    assert '这次没有计算' in (out / 'report.md').read_text()
    assert '## 论文卡片' in (out / 'report.md').read_text()


@pytest.mark.parametrize('target', ['daily_pm_ng_l,3,ppm\n', 'usual_pm_ng_l,3,ng/L\n', '', 'daily_pm_ng_l,2000,ng/L\n'])
def test_bad_target_clears_stale_results(tmp_path, target):
    proc, out = run(tmp_path, VALID)
    assert proc.returncode == 0
    proc, out = run(tmp_path, VALID, target)
    assert proc.returncode == 3
    assert not (out / 'levers.json').exists()
    assert all(x['value'] is None for x in json.loads((out / 'result.json').read_text())['outputs'].values())


def test_optional_pm10_and_age_boundary(tmp_path):
    proc, out = run(tmp_path, 'daily_pm_ng_l,7.8,ng/L\nusual_pm_ng_l,5,ng/L\n', extra=('--pollutant', 'pm10', '--age', '40'))
    assert proc.returncode == 0, proc.stderr
    report = (out / 'report.md').read_text()
    assert '50–85' in report and '相差' in report and '探索性' in report
    assert json.loads((out / 'result.json').read_text())['outputs']['step_difference']['value'] == pytest.approx(-412, abs=0.5)


def test_missing_age_and_missing_file(tmp_path):
    for extra in [[], ['--measurements', str(tmp_path / 'absent.csv'), '--age', '66']]:
        proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'), '--out', str(tmp_path / 'out'), *extra])
        assert proc.returncode == 3
