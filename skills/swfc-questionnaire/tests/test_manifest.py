"""Printed per-item scoring from Methods 2.2.1; no invented participant total."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate
from presets import INPUT_UNITS, ITEM_KEYS, RESPONSE_LABELS, BOUNDARY


def test_printed_response_scores():
    # Methods 2.2.1, Instructions (also Figure 1):
    # "0=never; 1=rarely, 2=sometimes, 3=frequently, 4=very frequently, 5=always"
    # These are printed per-term scores, not a worked individual total.
    printed = [(0, 'never'), (1, 'rarely'), (2, 'sometimes'),
               (3, 'frequently'), (4, 'very frequently'), (5, 'always')]
    for expected, label in printed:
        result = calculate(dict.fromkeys(ITEM_KEYS, expected))
        for index in range(1, 30):
            assert result[f'item_{index:02d}_score'] == expected
        assert RESPONSE_LABELS[expected] == label


def test_manifest_units_and_items():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s['unit'] for s in manifest['inputs']} == INPUT_UNITS
    assert len(ITEM_KEYS) == 29  # Methods and Table 2
    for spec in manifest['inputs'][:29]:
        assert spec['range'] == [0, 5]
        assert spec['required']


def run_cli(tmp_path, updates=None, omit=(), extra=(), age=None, sex=None):
    # Engineering fixture cycles through the printed response options.
    # Its total is deliberately NOT claimed as a paper example.
    values = {key: index % 6 for index, key in enumerate(ITEM_KEYS)}
    values.update(updates or {})
    source = tmp_path / 'measurements.csv'
    with source.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        for key, value in values.items():
            if key not in omit:
                writer.writerow([key, *(value if isinstance(value, tuple) else (value, '1'))])
        writer.writerows(extra)
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(source), '--out', str(out)]
    if age is not None:
        args += ['--age', age]
    if sex is not None:
        args += ['--sex', sex]
    return subprocess.run(args, capture_output=True, text=True), out


def test_report_and_result(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    for index, expected in enumerate((0, 1, 2, 3, 4, 5), 1):
        assert outputs[f'item_{index:02d}_score']['value'] == expected
    # Additivity is an implementation invariant, not a reproduced printed total.
    assert outputs['swfc_total_score']['value'] == sum(
        outputs[f'item_{index:02d}_score']['value'] for index in range(1, 30))
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert f'边界: {BOUNDARY}' in report
    assert '预印本，未经同行评审' in report
    assert '第27项' in report and '中文' in report
    assert '因子分' in report


@pytest.mark.parametrize('updates,omit,extra,age,sex', [
    ({'item_01_response': (1, 'kg')}, (), (), None, None),
    ({'item_01_response': 6}, (), (), None, None),
    ({'item_01_response': -1}, (), (), None, None),
    ({'item_01_response': 0.5}, (), (), None, None),
    ({'item_01_response': 'nan'}, (), (), None, None),
    ({'item_01_response': 'unknown'}, (), (), None, None),
    ({}, ('item_27_response',), (), None, None),
    ({}, (), [('item_01_response', 1, '1')], None, None),
    ({}, (), [('unknown', 0, '1')], None, None),
    ({}, (), (), 'nan', None),
    ({}, (), (), '121', None),
    ({}, (), (), None, 'unknown'),
])
def test_bad_inputs_exit3_and_clear_stale(tmp_path, updates, omit, extra, age, sex):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, updates, omit, extra, age, sex)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report
    assert f'边界: {BOUNDARY}' in report
    assert '你的结果' not in report


def test_numbered_aliases_and_context(tmp_path):
    proc, out = run_cli(tmp_path, omit=('item_01_response', 'item_27_response'),
                        extra=[('SWFC item 1', 2, '1'), ('寻词问卷第27项', 5, '1')],
                        age='70', sex='女')
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['item_01_score']['value'] == 2
    assert outputs['item_27_score']['value'] == 5


def test_missing_file_exit3(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'absent.csv'), '--out', str(out)])
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
