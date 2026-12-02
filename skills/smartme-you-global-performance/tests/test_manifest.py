"""S11 printed task means -> Table 3 printed global means.

These are aggregate arithmetic checks, not invented individual examples.
Linearity permits averaging the seven equally weighted group means. Accuracy
is printed to 0.1 percentage point and RT to 1 ms at both stages; the total
rounding error bounds are therefore 0.1 percentage point and 1 ms.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / 'skill.json').read_text())
# Supplementary Table S11, tasks #01 through #07, means only (not SE).
HEALTHY_ACC = [87.9, 92.6, 97.9, 88.4, 91.7, 93.5, 91.9]
HEALTHY_RT = [339, 340, 282, 276, 275, 270, 282]
PDCD_ACC = [59.1, 64.7, 69.7, 55.5, 56.7, 62.6, 67.6]
PDCD_RT = [425, 450, 392, 362, 366, 357, 421]


def measurements(accuracy=HEALTHY_ACC, rt=HEALTHY_RT):
    return {**dict(zip(presets.ACCURACY_KEYS, accuracy)),
            **dict(zip(presets.RT_KEYS, rt))}


def test_s11_to_table3_healthy():
    result = report.calculate(measurements())
    # Table 3 Healthy: Accuracy (%) 92.0 ± 1.2 SE; RT (ms) 295 ± 12 SE.
    assert result['global_accuracy_pct'] == pytest.approx(92.0, abs=0.1)
    assert result['global_reaction_time_ms'] == pytest.approx(295, abs=1)


def test_s11_to_table3_pdcd():
    result = report.calculate(measurements(PDCD_ACC, PDCD_RT))
    # Table 3 PDCD: Accuracy (%) 62.3 ± 2.8 SE; RT (ms) 396 ± 14 SE.
    assert result['global_accuracy_pct'] == pytest.approx(62.3, abs=0.1)
    assert result['global_reaction_time_ms'] == pytest.approx(396, abs=1)


def run_cli(tmp_path, replacements=None, omit=(), extra=(), flags=()):
    rows = []
    for key, value in measurements().items():
        if key not in omit:
            rows.append((key, *(replacements or {}).get(key, (value, presets.INPUT_UNITS[key]))))
    rows.extend(extra)
    source = tmp_path / 'session.csv'
    with source.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        writer.writerows(rows)
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(source), '--out', str(out), *flags],
                          capture_output=True, text=True)
    return proc, out


def test_manifest_units_and_normal_report(tmp_path):
    specs = {s['key']: s for s in MANIFEST['inputs'] if s['from'] == 'measurements'}
    assert {k: s['unit'] for k, s in specs.items()} == presets.INPUT_UNITS
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    values = json.loads((out / 'result.json').read_text())['outputs']
    assert values['global_accuracy_pct']['value'] == pytest.approx(92.0, abs=0.1)
    assert values['global_reaction_time_ms']['value'] == pytest.approx(295, abs=1)
    assert set(values) == {s['key'] for s in MANIFEST['outputs']}
    text = (out / 'report.md').read_text()
    assert text.index('论文卡片') < text.index('你的结果')
    assert presets.BOUNDARY in text
    assert '边界' in text
    assert not (out / 'problems.json').exists()


@pytest.mark.parametrize('replacement,omit,extra,kind', [
    ({}, ('task_7_reaction_time_ms',), (), 'missing'),
    ({'task_1_accuracy_pct': (101, '%')}, (), (), 'range'),
    ({'task_1_accuracy_pct': (-1, '%')}, (), (), 'range'),
    ({'task_1_reaction_time_ms': (0, 'ms')}, (), (), 'value'),
    ({'task_1_reaction_time_ms': (300, 'kg')}, (), (), 'unit'),
    ({'task_1_reaction_time_ms': ('NaN', 'ms')}, (), (), 'parse'),
    ({}, ('task_1_accuracy_pct',), (('Task #01 accuracy', 90, ''),), 'unit_missing'),
    ({}, (), (('任务1正确率', 90, '%'),), 'duplicate'),
    ({}, (), (('different_game', 1, '1'),), 'unknown'),
])
def test_invalid_inputs_exit3(tmp_path, replacement, omit, extra, kind):
    # First write a valid report, then verify errors remove stale results.
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, replacement, omit, extra)
    assert proc.returncode == 3, proc.stderr
    problems = json.loads((out / 'problems.json').read_text())['problems']
    assert kind in {p['kind'] for p in problems}
    assert not (out / 'result.json').exists()
    text = (out / 'report.md').read_text()
    assert '总体正确率：' not in text
    assert '论文卡片' in text and presets.BOUNDARY in text


def test_seconds_and_fraction_convert(tmp_path):
    proc, out = run_cli(tmp_path, omit=('task_1_reaction_time_ms', 'task_1_accuracy_pct'),
                        extra=(('任务1反应时', 0.339, 's'), ('任务1正确率', 0.879, '1')))
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['global_accuracy_pct']['value'] == pytest.approx(92.0, abs=0.1)
    assert result['global_reaction_time_ms']['value'] == pytest.approx(295, abs=1)


def test_no_file_returns_missing_inputs(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--out', str(out)], capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    keys = {p['key'] for p in json.loads((out / 'problems.json').read_text())['problems']}
    assert keys == set(presets.INPUT_UNITS)


def test_age_is_context_only(tmp_path):
    proc, out = run_cli(tmp_path, flags=('--age', '40', '--sex', '女'))
    assert proc.returncode == 0, proc.stderr
    assert '超出论文PDCD组55–90岁纳入范围' in (out / 'report.md').read_text()
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['global_accuracy_pct']['value'] == pytest.approx(92.0, abs=0.1)
