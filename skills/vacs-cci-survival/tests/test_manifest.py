"""Table 2 printed score/survival pairs, written before the implementation."""
import sys
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from presets import AGE_RANGE, INPUT_UNITS, SCORE_KEY, SCORE_RANGE, survival_percent


@pytest.mark.parametrize('score,expected', [
    (11.2, 96.8), (24.2, 90.8), (36.1, 68.1), (39.4, 58.2),
    (10.3, 97.2), (20.3, 93.7), (31.3, 79.9), (35.5, 69.8),
    (47.9, 29.0),
])
def test_table2_printed_score_survival(score, expected):
    # Both score and percent are printed to 0.1. The score rounding error
    # is propagated through the printed polynomial, plus 0.05 percentage
    # points for outcome rounding. No expected value comes from this code.
    low = survival_percent(score + 0.05) - 0.05
    high = survival_percent(score - 0.05) + 0.05
    assert low <= expected <= high


@pytest.mark.xfail(strict=True, reason='Appendix 2 equation 1 does not match these Table 2 cells within printed rounding; validation remains draft.')
@pytest.mark.parametrize('score,expected', [(43.9, 43.4), (54.8, 8.2), (39.3, 58.9)])
def test_table2_unresolved_examples(score, expected):
    assert survival_percent(score + 0.05) - 0.05 <= expected <= survival_percent(score - 0.05) + 0.05


def test_manifest_units_ranges_and_draft():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s.get('unit') for s in manifest['inputs']} == INPUT_UNITS
    specs = {s['key']: s for s in manifest['inputs']}
    assert specs[SCORE_KEY]['range'] == list(SCORE_RANGE)
    assert specs['age']['range'] == list(AGE_RANGE)
    assert manifest['validation']['status'] == 'draft'
    assert manifest['entry']['levers_json'] is True


def run_cli(tmp_path, rows='VACS-CCI,36.1,score\n', targets=None, age='65', sex='male'):
    source = tmp_path / 'measurements.csv'
    source.write_text('marker,value,unit\n' + rows)
    out = tmp_path / 'out'
    argv = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(source), '--out', str(out)]
    if age is not None:
        argv += ['--age', age]
    if sex is not None:
        argv += ['--sex', sex]
    if targets is not None:
        target_file = tmp_path / 'targets.csv'
        target_file.write_text('marker,value,unit\n' + targets)
        argv += ['--targets', str(target_file)]
    return subprocess.run(argv, capture_output=True, text=True), out


def test_report_and_printed_result(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / 'result.json').read_text())
    # Table 2, male/65/overall: printed score 36.1 -> 68.1%.
    assert result['outputs']['survival_10y_pct']['value'] == pytest.approx(68.1, abs=0.05)
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '草稿' in report and '边界:' in report
    assert '不能据此开始或停止药物、筛查或治疗' in report
    assert (out / 'levers.json').exists()
    assert not (out / 'problems.json').exists()


@pytest.mark.parametrize('rows,age,sex', [
    ('', '65', 'male'),
    ('VACS-CCI,36.1,mg/L\n', '65', 'male'),
    ('VACS-CCI,36.1,%\n', '65', 'male'),
    ('VACS-CCI,101,score\n', '65', 'male'),
    ('VACS-CCI,60,score\n', '65', 'male'),
    ('VACS-CCI,10,score\n', '65', 'male'),
    ('VACS-CCI,nan,score\n', '65', 'male'),
    ('VACS-CCI,<36.1,score\n', '65', 'male'),
    ('VACS-CCI,36.1,score\nVACS-CCI,39.4,score\n', '65', 'male'),
    ('CCI,36.1,score\n', '65', 'male'),
    ('VACS 2.0,36.1,score\n', '65', 'male'),
    ('VACS-CCI,36.1,score\n', '29', 'male'),
    ('VACS-CCI,36.1,score\n', '91', 'male'),
    ('VACS-CCI,36.1,score\n', 'nan', 'male'),
    ('VACS-CCI,36.1,score\n', '65', 'unknown'),
])
def test_bad_input_exit3_and_clears_stale_results(tmp_path, rows, age, sex):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, rows=rows, age=age, sex=sex)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report
    assert '你的结果' not in report and '边界:' in report


def test_targets_use_printed_examples(tmp_path):
    proc, out = run_cli(tmp_path, targets='VACS-CCI,24.2,score\n')
    assert proc.returncode == 0, proc.stderr
    data = json.loads((out / 'levers.json').read_text())
    # Independent Table 2 values, not snapshots of implementation output.
    assert data['current']['survival_10y_pct'] == pytest.approx(68.1, abs=0.05)
    assert data['targets']['survival_10y_pct'] == pytest.approx(90.8, abs=0.05)
    assert data['levers'][0]['survival_10y_pct'] == pytest.approx(90.8, abs=0.05)
    assert data['targets']['survival_10y_delta_pct'] == pytest.approx(90.8 - 68.1, abs=0.1)
    assert len(data['sensitivity']) == 1
    assert data['sensitivity'][0]['survival_10y_pct_per_unit'] < 0
    assert '不证明降分会延长寿命' in data['note_zh']


@pytest.mark.parametrize('target', ['', 'age,50,a\n', 'sex,1,1\n',
                                    'VACS-CCI,24.2,%\n', 'VACS-CCI,60,score\n',
                                    'unknown,20,score\n'])
def test_invalid_targets_exit3(tmp_path, target):
    proc, out = run_cli(tmp_path, targets=target)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()


def test_optional_context_not_imputed(tmp_path):
    proc, out = run_cli(tmp_path, age=None, sex=None)
    assert proc.returncode == 0, proc.stderr
    assert '未提供年龄' in (out / 'report.md').read_text()
    assert json.loads((out / 'result.json').read_text())['outputs']['survival_10y_pct']['value'] == pytest.approx(68.1, abs=0.05)


def test_missing_file_is_input_problem(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'missing.csv'), '--out', str(out)],
                          capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()


def test_sensitivity_and_probability_domain():
    from presets import sensitivity
    # Mathematical safeguards, not additional paper validation claims.
    for i in range(446):
        score = SCORE_RANGE[0] + i / 10
        assert 0 < survival_percent(score) < 100
        assert sensitivity(score) < 0
        epsilon = 1e-4
        numerical = (survival_percent(score + epsilon) - survival_percent(score - epsilon)) / (2 * epsilon)
        assert sensitivity(score) == pytest.approx(numerical, abs=1e-7)
