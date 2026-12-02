"""Tests written first from Results exposure examples and Table 2 (medRxiv v1)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets


def test_printed_pm25_example():
    # Results: usual 5.0, higher 7.6 ug/m3. Table 2: -3, -8, 6, -483.
    actual = report.evaluate({'pm_day_ng_l': 7.6, 'pm_mean_ng_l': 5.0}, 'pm25')
    assert actual['mvpa_difference_min_day'] == pytest.approx(-3, abs=1e-9)
    assert actual['lpa_difference_min_day'] == pytest.approx(-8, abs=1e-9)
    assert actual['sedentary_difference_min_day'] == pytest.approx(6, abs=1e-9)
    assert actual['steps_difference_day'] == pytest.approx(-483, abs=1e-9)


def test_printed_pm10_steps_example():
    # Results: usual 5.0, higher 7.8 ug/m3. Table 2: LPA -8, SB 8, steps -412.
    actual = report.evaluate({'pm_day_ng_l': 7.8, 'pm_mean_ng_l': 5.0}, 'pm10')
    assert actual['lpa_difference_min_day'] == pytest.approx(-8, abs=1e-9)
    assert actual['sedentary_difference_min_day'] == pytest.approx(8, abs=1e-9)
    assert actual['steps_difference_day'] == pytest.approx(-412, abs=1e-9)
    # Table S1 rounded PM10 MVPA terms do NOT reproduce Table 2's -2.
    # Do not fit or substitute coefficients to manufacture a match.
    assert actual['mvpa_difference_min_day'] != pytest.approx(-2, abs=0.5)


def test_manifest_matches_presets():
    m = json.loads((ROOT / 'skill.json').read_text())
    specs = {s['key']: s for s in m['inputs']}
    for key in presets.PM_KEYS:
        assert specs[key]['unit'] == 'ng/L'
        assert specs[key]['range'] == list(presets.PM_RANGE)
    assert specs['age']['range'] == list(presets.AGE_RANGE)
    assert m['validation']['status'] == 'draft'
    assert m['validation']['gap_zh'].startswith('预印本，未经同行评审')


def run_cli(tmp_path, rows, targets=None, extra=()):
    path = tmp_path / 'input.csv'
    path.write_text('marker,value,unit\n' + rows)
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(path), '--age', '66', '--sex', 'female',
            '--pollutant', 'pm25', '--source', 'personal', '--out', str(tmp_path / 'out')]
    if targets is not None:
        path = tmp_path / 'targets.csv'
        path.write_text('marker,value,unit\n' + targets)
        args += ['--targets', str(path)]
    return subprocess.run(args + list(extra), capture_output=True, text=True)


ROWS = '个人PM当日日均,7.6,ng/L\n个人PM监测期均值,5.0,ng/L\n'


def test_cli_paper_example_and_targets(tmp_path):
    done = run_cli(tmp_path, ROWS, 'pm_day_ng_l,5.0,ng/L\n')
    assert done.returncode == 0, done.stderr
    out = tmp_path / 'out'
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['steps_difference_day']['value'] == pytest.approx(-483)
    text = (out / 'report.md').read_text()
    assert text.index('论文卡片') < text.index('个人暴露情景')
    assert '边界：' + report.BOUNDARY in text
    levers = json.loads((out / 'levers.json').read_text())
    assert levers['schema'] == 'longevity-levers/1'
    assert len(levers['sensitivity']) == 2
    assert levers['targets']['outputs']['steps_difference_day'] == 0
    assert levers['levers'][0]['change']['steps_difference_day'] == pytest.approx(483)


def test_exact_unit_conversion(tmp_path):
    done = run_cli(tmp_path, 'pm_day_ng_l,0.0076,ug/L\npm_mean_ng_l,0.005,ug/L\n')
    assert done.returncode == 0, done.stderr
    result = json.loads((tmp_path / 'out/result.json').read_text())
    assert result['outputs']['steps_difference_day']['value'] == pytest.approx(-483)


@pytest.mark.parametrize('rows,targets,extra', [
    (ROWS.replace('ng/L', 'ppm'), None, ()),
    (ROWS.replace('7.6', '1001'), None, ()),
    (ROWS.splitlines()[0] + '\n', None, ()),
    (ROWS.replace('7.6', 'nan'), None, ()),
    (ROWS.replace('7.6', '-1'), None, ()),
    (ROWS.replace('ng/L', ''), None, ()),
    (ROWS, None, ('--source', 'area')),
    (ROWS, None, ('--pollutant', 'pm1')),
    (ROWS, None, ('--age', '49')),
    (ROWS, None, ('--age', 'abc')),
    (ROWS, 'pm_mean_ng_l,3,ng/L\n', ()),
    (ROWS, 'unknown,3,ng/L\n', ()),
    (ROWS, 'pm_day_ng_l,3,ppm\n', ()),
    (ROWS, '', ()),
])
def test_invalid_inputs_exit_three(tmp_path, rows, targets, extra):
    assert run_cli(tmp_path, ROWS).returncode == 0
    done = run_cli(tmp_path, rows, targets, extra)
    assert done.returncode == 3, done.stderr
    out = tmp_path / 'out'
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert not (out / 'result.json').exists()
    assert not (out / 'levers.json').exists()
    text = (out / 'report.md').read_text()
    assert '论文卡片' in text and '边界：' + report.BOUNDARY in text
    assert '个人暴露情景' not in text
