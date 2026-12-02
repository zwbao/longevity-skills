"""Printed adjacent-load contrasts: Results, construct validity, PDF p.14.

Mfixation=-0.405, M0-back=-0.040, M1-back=0.291, M2-back=0.923;
printed contrasts: 0.365, 0.331, 0.633. These are group estimates,
not a printed individual 2-back minus 0-back worked example.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate
from presets import INPUT_UNITS, INPUT_RANGE, BOUNDARY

PRINTED = {'pupil_fixation_z': -0.405, 'pupil_0back_z': -0.040,
           'pupil_1back_z': 0.291, 'pupil_2back_z': 0.923}


def test_printed_adjacent_contrasts():
    result = calculate(PRINTED)
    assert result['pupil_0back_minus_fixation_z'] == pytest.approx(0.365, abs=0.0015)
    assert result['pupil_1back_minus_0back_z'] == pytest.approx(0.331, abs=0.0015)
    # Three independently rounded quantities each have a half-unit error at 3 decimals.
    assert result['pupil_2back_minus_1back_z'] == pytest.approx(0.633, abs=0.0015)


def run_cli(tmp_path, rows=None):
    path = tmp_path / 'measurements.csv'
    if rows is None:
        rows = [(key, value, '1') for key, value in PRINTED.items()]
    with path.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        writer.writerows(rows)
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(path), '--out', str(tmp_path / 'out')],
                          capture_output=True, text=True)
    return proc, tmp_path / 'out'


def test_manifest_contract():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {x['key']: x['unit'] for x in manifest['inputs']} == INPUT_UNITS
    assert all(tuple(x['range']) == INPUT_RANGE for x in manifest['inputs'])
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')
    assert manifest['validation']['examples']


def test_cli_printed_contrasts_and_report(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['pupil_0back_minus_fixation_z']['value'] == pytest.approx(0.365, abs=0.0015)
    assert outputs['pupil_1back_minus_0back_z']['value'] == pytest.approx(0.331, abs=0.0015)
    assert outputs['pupil_2back_minus_1back_z']['value'] == pytest.approx(0.633, abs=0.0015)
    # Algebraic consistency only; the paper does NOT print a primary-score example.
    assert outputs['pupil_2back_minus_0back_z']['value'] == pytest.approx(
        outputs['pupil_2back_minus_1back_z']['value'] + outputs['pupil_1back_minus_0back_z']['value'])
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert BOUNDARY in report and '边界:' in report
    assert '预印本，未经同行评审' in report and '同一次' in report


def test_only_required_inputs_and_aliases(tmp_path):
    proc, out = run_cli(tmp_path, [('0-back标准化瞳孔均值', -0.040, '1'),
                                  ('2-back标准化瞳孔均值', 0.923, '1')])
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert set(outputs) == {'pupil_2back_minus_0back_z'}


@pytest.mark.parametrize('rows', [
    [], [('pupil_0back_z', -0.040, '1')],
    [('pupil_0back_z', -0.040, 'mm'), ('pupil_2back_z', 0.923, '1')],
    [('pupil_0back_z', -0.040, '1'), ('pupil_2back_z', 21, '1')],
    [('pupil_0back_z', 'nan', '1'), ('pupil_2back_z', 0.923, '1')],
    [('pupil_0back_z', -0.040, '1'), ('pupil_2back_z', 'inf', '1')],
    [('0-back标准化瞳孔均值', -0.040, ''), ('pupil_2back_z', 0.923, '1')],
    [('pupil_0back_z', -0.040, '%'), ('pupil_2back_z', 0.923, '1')],
    [('pupil_0back_z', -0.040, '1'), ('pupil_2back_z', 0.923, '1'), ('pupil_1back_z', 4, 'mm')],
    [('pupil_0back_z', -0.040, '1'), ('pupil_2back_z', 0.923, '1'), ('unknown', 1, '1')],
    [('pupil_0back_z', -0.040, '1'), ('pupil_0back_z', 0.291, '1'), ('pupil_2back_z', 0.923, '1')],
])
def test_invalid_inputs_exit3_clear_stale(tmp_path, rows):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and BOUNDARY in report


def test_missing_file(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'missing.csv'), '--out', str(tmp_path / 'out')])
    assert proc.returncode == 3
    assert (tmp_path / 'out/problems.json').exists()
