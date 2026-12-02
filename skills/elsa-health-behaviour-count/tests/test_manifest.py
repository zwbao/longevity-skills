"""Definition checks, not a claimed reproduction of a printed patient example.

Methods/Mediators: "Frequent alcohol consumption was defined as drinking 5 or
more days a week." The three binary mediators are summed. Results prints
"a mean health behaviour score of 1/3" (3 is the scale maximum, not a case).
No individual input/output example was found; validation remains draft.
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
from presets import INPUT_UNITS


def test_definition_at_printed_alcohol_cutoff():
    # Synthetic boundary input; binary presence=1 follows the printed definition.
    result = calculate({'current_smoker_indicator': 1, 'alcohol_days_per_week': 5,
                        'inactive_indicator': 1})
    assert result['frequent_alcohol_score'] == 1
    assert result['health_behaviour_count'] == 3  # printed scale maximum


def test_below_cutoff_does_not_count_alcohol():
    # Absence=0 is binary coding, not a published participant's score.
    result = calculate({'current_smoker_indicator': 0, 'alcohol_days_per_week': 4,
                        'inactive_indicator': 0})
    assert result['frequent_alcohol_score'] == 0
    assert result['health_behaviour_count'] == 0


def test_manifest_units():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s['unit'] for s in manifest['inputs']} == INPUT_UNITS
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')


def run_cli(tmp_path, updates=None, omit=(), extra=(), targets=None, flags=()):
    values = {'current_smoker_indicator': 1, 'alcohol_days_per_week': 5,
              'inactive_indicator': 1}
    values.update(updates or {})
    path = tmp_path / 'measurements.csv'
    with path.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        for key, value in values.items():
            if key not in omit:
                writer.writerow([key, *(value if isinstance(value, tuple) else (value, '1'))])
        writer.writerows(extra)
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(path), '--out', str(out), *flags]
    if targets is not None:
        target = tmp_path / 'targets.csv'
        target.write_text('marker,value,unit\n' + targets)
        args += ['--targets', str(target)]
    return subprocess.run(args, capture_output=True, text=True), out


def test_report_result_and_targets(tmp_path):
    proc, out = run_cli(tmp_path, targets='alcohol_days_per_week,4,1\n')
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['health_behaviour_count']['value'] == 3
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '边界:' in report and '未经同行评审' in report
    assert '不是个人痴呆概率' in report
    levers = json.loads((out / 'levers.json').read_text())
    assert levers['current']['health_behaviour_count'] == 3
    # Check accounting identities, not invented paper predictions.
    assert levers['targets']['health_behaviour_count'] == (
        levers['current']['health_behaviour_count'] - result['frequent_alcohol_score']['value'])
    assert levers['targets']['health_behaviour_count_delta'] == levers['levers'][0]['health_behaviour_count_delta']
    assert all('alternatives' in row for row in levers['sensitivity'])


@pytest.mark.parametrize('updates,omit,extra,targets,flags', [
    ({'alcohol_days_per_week': (5, 'g')}, (), (), None, ()),
    ({'alcohol_days_per_week': 8}, (), (), None, ()),
    ({'current_smoker_indicator': 0.5}, (), (), None, ()),
    ({'inactive_indicator': -1}, (), (), None, ()),
    ({'alcohol_days_per_week': 'nan'}, (), (), None, ()),
    ({}, ('inactive_indicator',), (), None, ()),
    ({}, (), [('Smoking', 0, '1')], None, ()),
    ({}, (), [('unknown', 0, '1')], None, ()),
    ({}, (), (), 'alcohol_days_per_week,5,g\n', ()),
    ({}, (), (), 'inactive_indicator,0.5,1\n', ()),
    ({}, (), (), 'unknown,0,1\n', ()),
    ({}, (), (), '', ()),
    ({}, (), (), None, ('--age', 'nan')),
    ({}, (), (), None, ('--sex', 'unknown')),
])
def test_input_problems_exit3_and_clear_stale(tmp_path, updates, omit, extra, targets, flags):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, updates, omit, extra, targets, flags)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and '边界:' in report
    assert '你的结果' not in report


def test_aliases_and_context(tmp_path):
    proc, out = run_cli(tmp_path, omit=('current_smoker_indicator', 'alcohol_days_per_week', 'inactive_indicator'),
                        extra=[('当前吸烟', 1, '1'), ('每周饮酒天数', 5, '1'),
                               ('Physical inactivity', 1, '1')], flags=('--age', '66', '--sex', '女'))
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['health_behaviour_count']['value'] == 3


def test_missing_file_exit3(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'absent.csv'), '--out', str(out)])
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
