"""Printed term reproduction first: Supplementary Table S1, p.7, panels A/B.

Noncarrier slope 0.00357 plus interaction −0.00858 = carrier slope −0.00501.
The footnote explicitly defines this addition. This checks a derived model term,
not an individual prediction or Figure 2A's native-unit transformation.
CLI fixtures below are synthetic; no personal worked example is printed.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as pr
import presets as p

MANIFEST = json.loads((ROOT / 'skill.json').read_text())


def test_table_s1_carrier_slope():
    # Table S1 A/B: inputs 0.00357, −0.00858; independently printed sum −0.00501.
    assert pr.group_slope(1, noncarrier=0.00357, interaction=-0.00858) == pytest.approx(-0.00501, abs=0.000005)
    assert pr.group_slope(0) == pytest.approx(0.00357, abs=0.000005)
    assert pr.group_slope(1) == pytest.approx(-0.00501, abs=0.000005)


def rows():
    # Synthetic straight line at Table 1 mean + one SD. Expected coefficient
    # is Table S1's printed per-SD annual association, not a fitted target.
    rate = 0.0355 + 0.0604
    return [
        ['la_first_cm', 3, 'cm'],
        ['la_second_cm', 3 + rate * 3, 'cm'],
        ['la_third_cm', 3 + rate * 7, 'cm'],
        ['second_elapsed_years', 3, 'a'],
        ['third_elapsed_years', 7, 'a'],
        ['apoe4_carrier', 1, '1'],
    ]


def run(tmp_path, data):
    f = tmp_path / 'measurements.csv'
    f.write_text('marker,value,unit\n' + ''.join(','.join(map(str, row)) + '\n' for row in data))
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / MANIFEST['entry']['script']), '--measurements', str(f), '--out', str(out)], capture_output=True, text=True)
    return proc, out


def test_cli_one_sd_contrast(tmp_path):
    proc, out = run(tmp_path, rows())
    assert proc.returncode == 0, proc.stderr
    values = json.loads((out / 'result.json').read_text())['outputs']
    assert values['annual_contrast_sd_per_year']['value'] == pytest.approx(-0.00501, abs=0.000005)
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的输入')
    assert '预印本，未经同行评审' in report and '边界:' in report
    assert '不能解释为脑室缩小' in report


def test_manifest_units_and_parameters():
    assert {x['key']: x.get('unit') for x in MANIFEST['inputs']} == p.INPUT_UNITS
    assert p.LA_MEAN == 0.0355 and p.LA_SD == 0.0604  # Table 1B
    assert p.NONCARRIER == 0.00357 and p.INTERACTION == -0.00858  # Table S1
    assert MANIFEST['validation']['status'] == 'draft'
    assert MANIFEST['validation']['gap_zh'].startswith('预印本，未经同行评审')


@pytest.mark.parametrize('bad', ['unit', 'range', 'missing', 'fractional_carrier', 'order', 'nonfinite'])
def test_invalid_inputs_exit_three(tmp_path, bad):
    data = rows()
    if bad == 'unit': data[0][2] = 'mL'
    if bad == 'range': data[0][1] = 35
    if bad == 'missing': data.pop(1)
    if bad == 'fractional_carrier': data[-1][1] = 0.5
    if bad == 'order': data[3][1] = 8
    if bad == 'nonfinite': data[0][1] = 'NaN'
    proc, out = run(tmp_path, data)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert all(v['value'] is None for v in json.loads((out / 'result.json').read_text())['outputs'].values())
    assert '你的输入' not in (out / 'report.md').read_text()
    assert '论文卡片' in (out / 'report.md').read_text()


def test_mm_conversion_and_chinese_alias(tmp_path):
    data = rows()
    data[0] = ['首次左房内径', 30, 'mm']
    proc, out = run(tmp_path, data)
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['annual_contrast_sd_per_year']['value'] == pytest.approx(-0.00501, abs=0.000005)


def test_ols_uses_middle_observation_and_actual_spacing():
    # Algebraic fixture, not a paper validation example: x=(0,1,3), y=(3,4,3).
    # Sum cross-products=-1/3, sum squares=14/3, hence slope=-1/14.
    assert pr.ols_slope([3, 4, 3], [0, 1, 3]) == pytest.approx(-1 / 14)


def test_negative_contrast_ci_order():
    result = pr.contrast_for_rate(p.LA_MEAN - p.LA_SD, 1)
    # Table S1 carrier CI transformed by a negative one-SD contrast.
    assert result['annual_contrast_ci_low'] == pytest.approx(0.00112)
    assert result['annual_contrast_ci_high'] == pytest.approx(0.00890)


def test_failed_rerun_clears_previous_result(tmp_path):
    assert run(tmp_path, rows())[0].returncode == 0
    proc, out = run(tmp_path, rows()[:-1])
    assert proc.returncode == 3
    assert all(v['value'] is None for v in json.loads((out / 'result.json').read_text())['outputs'].values())
