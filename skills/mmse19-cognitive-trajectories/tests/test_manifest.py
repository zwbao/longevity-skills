"""Paper Methods supplies categorical examples, not numeric personal examples.

These tests check the printed rules; they do NOT establish numeric reproduction.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import classify_states, cognitive_state
from presets import INPUT_UNITS, SCORE_KEYS


def test_printed_fluctuating_examples():
    # Statistical analysis, PDF p.4: "transitions from no cognitive deficit
    # to cognitive deficit and back, or vice versa."
    assert classify_states(('no_deficit', 'deficit', 'no_deficit')) == 'fluctuating'
    assert classify_states(('deficit', 'no_deficit', 'deficit')) == 'fluctuating'


@pytest.mark.parametrize('states,expected', [
    (('no_deficit',) * 3, 'stable'),
    (('deficit',) * 3, 'stable'),
    (('no_deficit', 'no_deficit', 'deficit'), 'worsening'),
    (('no_deficit', 'deficit', 'deficit'), 'worsening'),
    (('deficit', 'deficit', 'no_deficit'), 'improving'),
    (('deficit', 'no_deficit', 'no_deficit'), 'improving'),
])
def test_other_printed_rules(states, expected):
    # Methods p.4: unchanged / no deficit to deficit / deficit to no deficit.
    assert classify_states(states) == expected


def test_printed_cutoff_boundaries():
    # Cognitive function, PDF p.3: <=12 deficit; >=13 no deficit.
    # Boundary rule checks, not an independently printed worked example.
    assert cognitive_state(12) == 'deficit'
    assert cognitive_state(13) == 'no_deficit'


def test_manifest_units():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s['unit'] for s in manifest['inputs']} == INPUT_UNITS
    for spec in manifest['inputs']:
        if spec['key'] in SCORE_KEYS:
            assert spec['range'] == [0, 19]
    assert manifest['validation']['status'] == 'draft'


def run_cli(tmp_path, updates=None, omit=(), extra=(), scale='19', age=None, sex=None):
    # Synthetic boundary fixture; no claim that this is a paper participant.
    values = dict(zip(SCORE_KEYS, (13, 12, 13)))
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
    if scale is not None:
        args += ['--scale-max', scale]
    if age is not None:
        args += ['--age', age]
    if sex is not None:
        args += ['--sex', sex]
    return subprocess.run(args, capture_output=True, text=True), out


def test_report_and_result(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['trajectory']['value'] == 'fluctuating'
    assert outputs['second_state']['value'] == 'deficit'
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '边界:' in report and '不能诊断痴呆' in report
    assert '暂定' in report and '死亡' in report and '30' in report


@pytest.mark.parametrize('updates,omit,extra,scale,age,sex', [
    ({SCORE_KEYS[0]: (13, 'mg/dL')}, (), (), '19', None, None),
    ({SCORE_KEYS[0]: 20}, (), (), '19', None, None),
    ({SCORE_KEYS[0]: -1}, (), (), '19', None, None),
    ({SCORE_KEYS[1]: 12.5}, (), (), '19', None, None),
    ({SCORE_KEYS[1]: 'nan'}, (), (), '19', None, None),
    ({}, (SCORE_KEYS[2],), (), '19', None, None),
    ({}, (), [(SCORE_KEYS[0], 12, '1')], '19', None, None),
    ({}, (), [('MMSE', 13, '1')], '19', None, None),
    ({}, (), (), '30', None, None),
    ({}, (), (), None, None, None),
    ({}, (), (), 'nineteen', None, None),
    ({}, (), (), '19', 'nan', None),
    ({}, (), (), '19', '59', None),
    ({}, (), (), '19', None, 'unknown'),
])
def test_invalid_inputs_exit3(tmp_path, updates, omit, extra, scale, age, sex):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, updates, omit, extra, scale, age, sex)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and '边界:' in report
    assert '你的结果' not in report


def test_aliases_and_context(tmp_path):
    proc, out = run_cli(tmp_path, omit=SCORE_KEYS,
                        extra=[('首次19分简版MMSE', 13, '1'),
                               ('second abbreviated MMSE 19', 12, '1'),
                               ('第三次19分简版MMSE', 13, '1')], age='70', sex='女')
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['trajectory']['value'] == 'fluctuating'


def test_missing_file_exit3(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'absent.csv'),
                           '--scale-max', '19', '--out', str(out)])
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
