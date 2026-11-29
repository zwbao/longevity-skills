"""Expected outputs transcribed from Studenski et al., Table 2 and eTable 3 before implementation."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))


def test_table_2_printed_values():
    from personal_report import lookup
    # Table 2, >=0.8 to <1.0 m/s; six sex/age columns, then the same six at 10 years.
    expected_5 = [(85,82,88), (75,69,79), (54,43,64), (93,91,95), (89,86,91), (73,59,83)]
    expected_10 = [(67,62,71), (43,36,50), (14,7,25), (80,75,83), (62,56,68), (39,22,56)]
    for i, (sex, age) in enumerate((s,a) for s in ('male','female') for a in (65,75,85)):
        result = lookup(age, sex, 0.8)
        assert tuple(result[k] for k in ('survival_5y_pct','survival_5y_lower_pct','survival_5y_upper_pct')) == expected_5[i]
        assert tuple(result[k] for k in ('survival_10y_pct','survival_10y_lower_pct','survival_10y_upper_pct')) == expected_10[i]


def test_etable_3_printed_values():
    from personal_report import lookup
    # eTable 3, 0.8<=Speed<1.0, male/female x 65-74/75-84/85+.
    expected = [(13.1,12.2,14.0), (8.8,8.0,9.6), (6.0,5.2,6.9),
                (17.4,15.9,19.0), (11.4,10.7,12.2), (9.1,7.3,10.9)]
    for i, (sex, age) in enumerate((s,a) for s in ('male','female') for a in (65,75,85)):
        result = lookup(age, sex, 0.8)
        assert tuple(result[k] for k in ('median_survival_years','median_survival_lower_years','median_survival_upper_years')) == expected[i]


def run(tmp_path, body='four_meter_walk_time_s,5,s\n', age='75', sex='male', target=None):
    inp = tmp_path / 'input.csv'
    inp.write_text('item,value,unit\n' + body)
    out = tmp_path / 'out'
    cmd = [sys.executable, str(ROOT/'scripts/personal_report.py'), '--measurements', str(inp), '--out', str(out)]
    if age is not None: cmd += ['--age', age]
    if sex is not None: cmd += ['--sex', sex]
    if target is not None:
        path = tmp_path / 'target.csv'
        path.write_text('item,value,unit\n' + target)
        cmd += ['--targets', str(path)]
    return subprocess.run(cmd, capture_output=True, text=True), out


def test_manifest_matches_presets():
    from presets import INPUTS, OUTPUTS
    m = json.loads((ROOT/'skill.json').read_text())
    assert {s['key']:s.get('unit','') for s in m['inputs']} == INPUTS
    assert {s['key'] for s in m['outputs']} == set(OUTPUTS)


def test_cli_printed_result_and_targets(tmp_path):
    p,out = run(tmp_path, target='four_meter_walk_time_s,4,s\n')
    assert p.returncode == 0, p.stderr
    outputs = json.loads((out/'result.json').read_text())['outputs']
    assert outputs['survival_5y_pct']['value'] == 75
    assert outputs['survival_10y_pct']['value'] == 43
    assert outputs['median_survival_years']['value'] == 8.8
    lev = json.loads((out/'levers.json').read_text())
    # Table 2 / eTable 3 male 75-84, 1.0<=speed<1.2.
    assert lev['targets']['outputs']['survival_5y_pct'] == 83
    assert lev['targets']['outputs']['survival_10y_pct'] == 53
    assert lev['targets']['outputs']['median_survival_years'] == 10.7
    assert lev['levers'][0]['outputs'] == lev['targets']['outputs']
    text = (out/'report.md').read_text()
    assert text.index('10.1001/jama.2010.1923') < text.index('你的查表结果')
    assert '边界' in text and '不代表' in text


@pytest.mark.parametrize('body,age,sex', [
    ('four_meter_walk_time_s,5,mg/L\n','75','male'),
    ('four_meter_walk_time_s,0,s\n','75','male'),
    ('four_meter_walk_time_s,500,s\n','75','male'),
    ('four_meter_walk_time_s,nan,s\n','75','male'),
    ('','75','male'), ('four_meter_walk_time_s,5,s\n','64','male'),
    ('four_meter_walk_time_s,5,s\n',None,'male'),
    ('four_meter_walk_time_s,5,s\n','75',None),
    ('four_meter_walk_time_s,5,s\n','nan','male'),
    ('四米步行用时,5,\n','75','male'),
    ('four_meter_walk_time_s,5,s\nfour_meter_walk_time_s,6,s\n','75','male'),
])
def test_invalid_input_exit_3(tmp_path, body, age, sex):
    p,out = run(tmp_path, body, age, sex)
    assert p.returncode == 3, p.stderr
    assert json.loads((out/'problems.json').read_text())['problems']
    assert not (out/'result.json').exists()
    assert not (out/'levers.json').exists()
    assert '你的查表结果' not in (out/'report.md').read_text()
    assert '10.1001/jama.2010.1923' in (out/'report.md').read_text()


def test_units_and_unknown_targets(tmp_path):
    p,out = run(tmp_path, '4-m walk time,5000,ms\n')
    assert p.returncode == 0
    assert json.loads((out/'result.json').read_text())['outputs']['survival_5y_pct']['value'] == 75
    p,out = run(tmp_path, target='age,70,a\n')
    assert p.returncode == 3
    assert not (out/'result.json').exists()  # no stale result after failed rerun


def test_ne_is_not_zero(tmp_path):
    p,out = run(tmp_path, 'four_meter_walk_time_s,2.5,s\n', '85', 'female')
    assert p.returncode == 0
    r = json.loads((out/'result.json').read_text())['outputs']
    for key in ('survival_5y_pct','survival_10y_pct','median_survival_years'):
        assert r[key]['value'] is None
    assert '无法估计' in (out/'report.md').read_text()


def test_all_cutoffs_and_age_boundaries():
    from personal_report import lookup
    from presets import SPEED_LABELS
    for i, speed in enumerate((0.3,0.4,0.6,0.8,1.0,1.2,1.4)):
        assert lookup(75,'male',speed)['gait_speed_group'] == SPEED_LABELS[i]
        if i: assert lookup(75,'male',speed-1e-8)['gait_speed_group'] == SPEED_LABELS[i-1]
    assert lookup(74.999,'male',0.8)['survival_5y_pct'] == 85
    assert lookup(75,'male',0.8)['survival_5y_pct'] == 75
    assert lookup(85,'male',0.8)['survival_5y_pct'] == 54
