"""Source checks first; these do not claim reproduction of a personal alert example.

S1 prints reference means, not individual alert classifications. Fig. 3 prints
female cases with NAMA percentages 62.35 and 6.39, but no alert output or SMD.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets


def test_supplemental_figure_s1_printed_alerts():
    # S1A: Female Alert = 17.22; Male Alert = 23.18 (SMD).
    # S1B: Female Alert = 26.53; Male Alert = 36.53 (NAMA/TAMA %).
    assert presets.ALERTS == {
        'female': {'smd_hu': 17.22, 'nama_tama_pct': 26.53},
        'male': {'smd_hu': 23.18, 'nama_tama_pct': 36.53},
    }


def run_report(tmp_path, rows, age='75', sex='female', protocol=True):
    if protocol:
        rows = rows + [('ct_noncontrast', '1', 'score'), ('ct_level_l3', '1', 'score'),
                       ('ct_slice_thickness_mm', '5', 'mm')]
    path = tmp_path / 'input.csv'
    path.write_text('item,value,unit\n' + '\n'.join(','.join(row) for row in rows) + '\n')
    out = tmp_path / 'out'
    command = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
               '--measurements', str(path), '--out', str(out)]
    if age is not None:
        command += ['--age', age]
    if sex is not None:
        command += ['--sex', sex]
    proc = subprocess.run(command, capture_output=True, text=True)
    return proc, out


def result(out):
    return {k: v['value'] for k, v in json.loads((out / 'result.json').read_text())['outputs'].items()}


@pytest.mark.parametrize('age,nama', [('75', '62.35'), ('77', '6.39')])
def test_figure3_printed_inputs_are_read_without_change(tmp_path, age, nama):
    # Fig.3 A: F,75y,NAMA62.35%; B: F,77y,NAMA6.39%.
    # Readout of these inputs is NOT a printed personal alert validation.
    proc, out = run_report(tmp_path, [('NAMA/TAMA', nama, '%')], age=age)
    assert proc.returncode == 0, proc.stderr
    assert result(out)['nama_tama_pct'] == float(nama)
    assert result(out)['nama_tama_alert_pct'] == 26.53
    assert result(out)['smd_position'] is None
    report = (out / 'report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的结果')
    assert presets.BOUNDARY in report and 'draft' in report


@pytest.mark.parametrize('sex,smd,nama', [('female', '17.22', '26.53'), ('male', '23.18', '36.53')])
def test_exact_reference_lines_are_separate(tmp_path, sex, smd, nama):
    proc, out = run_report(tmp_path, [('SMD', smd, 'HU'), ('NAMA/TAMA', nama, '%')], sex=sex)
    assert proc.returncode == 0, proc.stderr
    assert result(out)['smd_position'] == 'on_line'
    assert result(out)['nama_tama_position'] == 'on_line'


def test_opposite_sides_not_combined(tmp_path):
    # Synthetic software behavior, no clinical expected score is invented.
    proc, out = run_report(tmp_path, [('SMD', '10', 'HU'), ('NAMA/TAMA', '60', '%')])
    assert proc.returncode == 0
    assert result(out)['smd_position'] == 'below_line'
    assert result(out)['nama_tama_position'] == 'above_line'
    assert '不能合并' in (out / 'report.md').read_text()


@pytest.mark.parametrize('sex,fraction,expected', [('female', '0.2653', 26.53), ('male', '0.3653', 36.53)])
def test_fraction_conversion(tmp_path, sex, fraction, expected):
    proc, out = run_report(tmp_path, [('正常衰减肌肉占比', fraction, '1')], sex=sex)
    assert proc.returncode == 0
    assert result(out)['nama_tama_pct'] == expected
    assert result(out)['nama_tama_position'] == 'on_line'


@pytest.mark.parametrize('fraction,position', [('0.2652999999', 'below_line'), ('0.2653000001', 'above_line')])
def test_near_line_is_not_rounded_into_equality(tmp_path, fraction, position):
    proc, out = run_report(tmp_path, [('NAMA/TAMA', fraction, '1')])
    assert proc.returncode == 0
    assert result(out)['nama_tama_position'] == position


@pytest.mark.parametrize('rows,age,sex,protocol', [
    ([('SMD', '20', 'mg/dL')], '75', 'female', True),
    ([('SMD', '151', 'HU')], '75', 'female', True),
    ([('NAMA/TAMA', '101', '%')], '75', 'female', True),
    ([('NAMA/TAMA', '0.6', '')], '75', 'female', True),
    ([('SMD', 'nan', 'HU')], '75', 'female', True),
    ([], '75', 'female', True),
    ([('SMD', '20', 'HU')], None, 'female', True),
    ([('SMD', '20', 'HU')], '64', 'female', True),
    ([('SMD', '20', 'HU')], 'nan', 'female', True),
    ([('SMD', '20', 'HU')], '75', None, True),
    ([('SMD', '20', 'HU')], '75', 'unknown', True),
    ([('SMD', '20', 'HU')], '75', 'female', False),
    ([('SMD', '20', 'HU'), ('ct_noncontrast', '0', 'score'),
      ('ct_level_l3', '1', 'score'), ('ct_slice_thickness_mm', '5', 'mm')], '75', 'female', False),
    ([('SMD', '20', 'HU'), ('ct_noncontrast', '1', 'score'),
      ('ct_level_l3', '0', 'score'), ('ct_slice_thickness_mm', '5', 'mm')], '75', 'female', False),
    ([('SMD', '20', 'HU'), ('ct_noncontrast', '1', 'score'),
      ('ct_level_l3', '1', 'score'), ('ct_slice_thickness_mm', '1', 'mm')], '75', 'female', False),
])
def test_input_errors_stop_with_problems(tmp_path, rows, age, sex, protocol):
    proc, out = run_report(tmp_path, rows, age, sex, protocol)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '## 你的结果' not in report
    assert '## 论文卡片' in report and presets.BOUNDARY in report


def test_rerun_cleans_previous_result(tmp_path):
    proc, out = run_report(tmp_path, [('SMD', '20', 'HU')])
    assert proc.returncode == 0
    proc, out = run_report(tmp_path, [('SMD', '2000', 'HU')])
    assert proc.returncode == 3 and not (out / 'result.json').exists()
    proc, out = run_report(tmp_path, [('SMD', '20', 'HU')])
    assert proc.returncode == 0 and not (out / 'problems.json').exists()


def test_manifest_contract():
    m = json.loads((ROOT / 'skill.json').read_text())
    specs = {s['key']: s for s in m['inputs']}
    assert specs['smd_hu']['unit'] == presets.UNITS['smd_hu'] == 'HU'
    assert specs['nama_tama_pct']['unit'] == presets.UNITS['nama_tama_pct'] == '%'
    assert specs['nama_tama_pct']['accept'] == {'1': 100}
    assert specs['nama_tama_pct']['unit_required']
    assert m['validation']['status'] == 'draft'
    assert m['inputs_status'] == 'draft'
