"""Printed expected values: Buysse et al. 1989 Appendix pp. 211–213."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate, latency_points, duration_points, efficiency_points, sum_points
from presets import INPUT_UNITS, FREQUENCY_KEYS


def test_printed_latency_per_term():
    # Appendix p. 211, Component 2, Q2: "16-30 minutes 1"; "31-60 minutes 2".
    for minutes in (16, 30):
        assert latency_points(minutes) == 1
    for minutes in (31, 60):
        assert latency_points(minutes) == 2


def test_printed_component_sum_table():
    # Appendix pp. 211/213 prints sum 0 -> 0, 1-2 -> 1, 3-4 -> 2, 5-6 -> 3.
    for raw, expected in [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (5, 3), (6, 3)]:
        assert sum_points(raw, 'paired') == expected
    # Appendix p. 212 prints 0 -> 0, 1-9 -> 1, 10-18 -> 2, 19-27 -> 3.
    for raw, expected in [(0, 0), (1, 1), (9, 1), (10, 2), (18, 2), (19, 3), (27, 3)]:
        assert sum_points(raw, 'disturbance') == expected


def test_author_guidelines_boundaries():
    # Official PSQI Scoring.doc: underlined inequalities mean inclusive endpoints.
    for hours, score in [(7, 0), (6, 1), (5, 2)]:
        assert duration_points(hours) == score
    for percent, score in [(85, 0), (75, 1), (65, 2)]:
        assert efficiency_points(percent) == score
    assert latency_points(15) == 0


def test_manifest_units():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s['unit'] for s in manifest['inputs']} == INPUT_UNITS


def severe_answers():
    # Synthetic endpoint fixture, not an observed participant: all components severe.
    return dict.fromkeys(FREQUENCY_KEYS, 3) | {
        'q1_bedtime_h': 22, 'q2_latency_min': 120, 'q3_getup_h': 6,
        'q4_sleep_h': 4, 'q6_quality_score': 3, 'q9_enthusiasm_score': 3,
        'q5j_comment_present': 1}


def run_cli(tmp_path, updates=None, omit=(), extra=(), age=None, sex=None):
    values = severe_answers()
    values.update(updates or {})
    source = tmp_path / 'answers.csv'
    with source.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        for key, value in values.items():
            if key not in omit:
                writer.writerow([key, *(value if isinstance(value, tuple) else (value, INPUT_UNITS[key]))])
        writer.writerows(extra)
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--measurements', str(source), '--out', str(out)]
    if age is not None:
        args += ['--age', age]
    if sex is not None:
        args += ['--sex', sex]
    return subprocess.run(args, capture_output=True, text=True), out


def test_report_printed_maximum(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    # Appendix p. 211 explicitly prints 21 for severe difficulties in all areas.
    assert result['psqi_global_score']['value'] == 21
    for key in ('subjective_quality_score', 'sleep_latency_score', 'sleep_duration_score',
                'sleep_efficiency_score', 'sleep_disturbance_score', 'medication_score', 'daytime_dysfunction_score'):
        assert result[key]['value'] == 3
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '边界:' in report and '不能据此开始或停用药物' in report
    assert '过去一个月' in report


@pytest.mark.parametrize('updates,omit,extra,age,sex', [
    ({'q4_sleep_h': (4, 'kg')}, (), (), None, None),
    ({'q4_sleep_h': 25}, (), (), None, None),
    ({'q5a_frequency_score': 0.5}, (), (), None, None),
    ({'q1_bedtime_h': 24}, (), (), None, None),
    ({'q3_getup_h': 22}, (), (), None, None),
    ({'q4_sleep_h': 9}, (), (), None, None),
    ({'q2_latency_min': 'nan'}, (), (), None, None),
    ({}, ('q5j_frequency_score',), (), None, None),
    ({}, ('q5j_comment_present',), (), None, None),
    ({}, (), [('q4_sleep_h', 3, 'h')], None, None),
    ({}, (), [('unknown', 0, '1')], None, None),
    ({}, (), (), 'nan', None),
    ({}, (), (), None, 'unknown'),
])
def test_input_problem_clears_stale_result(tmp_path, updates, omit, extra, age, sex):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, updates, omit, extra, age, sex)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and '边界:' in report
    assert '你的结果' not in report


def test_conversions_aliases_and_same_day_sleep(tmp_path):
    proc, out = run_cli(tmp_path, {'q1_bedtime_h': (1320, 'min'), 'q4_sleep_h': (240, 'min')},
                        omit=('q2_latency_min',), extra=[('入睡用时', 2, 'h')], age='70', sex='女')
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['psqi_global_score']['value'] == 21
    night = calculate(severe_answers())
    daytime = calculate(severe_answers() | {'q1_bedtime_h': 8, 'q3_getup_h': 16})
    assert daytime == night


def test_q5j_comment_rule():
    # Author's 2005 rule explicitly sets Q5j to 0 when comment is missing.
    result = calculate(severe_answers() | {'q5j_comment_present': 0})
    assert result['q5j_effective_score'] == 0


def test_missing_file(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'), '--measurements',
                           str(tmp_path / 'absent.csv'), '--out', str(out)], capture_output=True)
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
