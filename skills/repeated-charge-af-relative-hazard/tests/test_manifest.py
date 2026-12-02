"""Printed per-percentage-point contrasts; not independent patient validation."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import contrast, evaluate
import presets


def test_printed_primary_unit_contrast():
    # Results: a 1% increase, Model 1 HR = 1.14. Scores are percentages.
    assert contrast({4: 1}, 'primary', 'pooled', 1) == pytest.approx(1.14)


def test_printed_secondary_unit_contrast():
    # Results: a 1% increase, Model 1 HR = 1.11.
    assert contrast({4: 1}, 'secondary', 'pooled', 1) == pytest.approx(1.11)


def test_printed_sex_contrasts():
    # Table 4 / Results: one percentage point, male 1.12; female 1.21.
    assert contrast({4: 1}, 'primary', 'male', 1) == pytest.approx(1.12)
    assert contrast({4: 1}, 'primary', 'female', 1) == pytest.approx(1.21)


@pytest.mark.parametrize('analysis,sex,rows', [
    ('primary', 'pooled', [[1.14], [1.08, 1.10], [1.07, 1.06, 1.09], [1.07, 1.06, 1.07, 1.03]]),
    ('secondary', 'pooled', [[1.11], [1.07, 1.07], [1.05, 0.96, 1.23], [1.05, 0.96, 1.22, 1.01]]),
    ('primary', 'male', [[1.12], [1.07, 1.09], [1.07, 1.05, 1.08], [1.06, 1.05, 1.07, 1.02]]),
    ('primary', 'female', [[1.21], [1.15, 1.07], [1.14, 1.04, 1.09], [1.14, 1.04, 1.08, 0.98]]),
])
def test_printed_per_term_contrasts(analysis, sex, rows):
    # Table 2 and Table 4, visits ordered 4,3,2,1. Other differences = 0.
    for model, row in enumerate(rows, 1):
        for j, expected in enumerate(row):
            delta = {v: int(v == 4-j) for v in range(4, 4-model, -1)}
            assert contrast(delta, analysis, sex, model) == pytest.approx(expected)


def run(tmp_path, rows, extra=(), targets=None):
    path = tmp_path / 'input.csv'
    path.write_text('marker,value,unit\n' + rows, encoding='utf-8')
    out = tmp_path / 'out'
    cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
           '--measurements', str(path), '--out', str(out), *extra]
    if targets is not None:
        target = tmp_path / 'targets.csv'
        target.write_text('marker,value,unit\n' + targets, encoding='utf-8')
        cmd += ['--targets', str(target)]
    return subprocess.run(cmd, capture_output=True, text=True), out


def test_manifest_and_cli_printed_contrast(tmp_path):
    manifest = json.loads((ROOT / 'skill.json').read_text())
    specs = {x['key']: x for x in manifest['inputs']}
    for key in presets.SCORE_KEYS:
        assert specs[key]['unit'] == '%'
        assert specs[key]['range'] == list(presets.SCORE_RANGE)
        assert specs[key]['accept'] == {'1': 100}
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')
    result, out = run(tmp_path, 'CHARGE-AF visit 4,1,%\nReference CHARGE-AF visit 4,0,%\n')
    assert result.returncode == 0, result.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['relative_hazard']['value'] == pytest.approx(1.14)
    report = (out / 'report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的结果')
    assert '边界：' in report and '预印本，未经同行评审' in report


def test_fraction_conversion_and_target(tmp_path):
    result, out = run(tmp_path, 'visit4_pct,0.02,1\nreference_visit4_pct,1,%\n',
                      targets='visit4_pct,1,%\n')
    assert result.returncode == 0, result.stderr
    data = json.loads((out / 'levers.json').read_text())
    assert data['current']['relative_hazard'] == pytest.approx(1.14)
    assert data['targets']['outputs']['relative_hazard'] == pytest.approx(1)
    assert len(data['levers']) == 1
    assert all(not s['modifiable'] for s in data['sensitivity'] if s['key'].startswith('reference'))


def test_joint_fractional_contrasts_compose():
    # Algebraic check anchored to Table 2 Model 4's printed per-term HRs.
    a = contrast({4: .5, 3: .5, 2: .5, 1: .5}, 'primary', 'pooled', 4)
    assert a*a == pytest.approx(1.07 * 1.06 * 1.07 * 1.03)


@pytest.mark.parametrize('rows,extra,targets', [
    ('visit4_pct,1,mg/L\nreference_visit4_pct,0,%\n', (), None),
    ('visit4_pct,101,%\nreference_visit4_pct,0,%\n', (), None),
    ('visit4_pct,nan,%\nreference_visit4_pct,0,%\n', (), None),
    ('CHARGE-AF visit 4,1,\nreference_visit4_pct,0,%\n', (), None),
    ('visit4_pct,1,%\n', (), None),
    ('visit4_pct,1,%\nreference_visit4_pct,0,%\n', ('--model', '4'), None),
    ('visit4_pct,1,%\nreference_visit4_pct,0,%\n', ('--analysis', 'secondary', '--sex', 'female'), None),
    ('visit4_pct,1,%\nreference_visit4_pct,0,%\n', (), 'visit3_pct,1,%\n'),
    ('visit4_pct,1,%\nreference_visit4_pct,0,%\n', (), 'reference_visit4_pct,1,%\n'),
    ('visit4_pct,1,%\nreference_visit4_pct,0,%\n', (), 'unknown,1,%\n'),
    ('', (), None),
])
def test_input_problems_clear_outputs(tmp_path, rows, extra, targets):
    good, out = run(tmp_path, 'visit4_pct,1,%\nreference_visit4_pct,0,%\n')
    assert good.returncode == 0
    result, out = run(tmp_path, rows, extra, targets)
    assert result.returncode == 3, result.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    assert '这次没有计算' in (out / 'report.md').read_text()
