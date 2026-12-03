"""Figure 1c coefficient audit and interface tests; NOT a printed patient example.

No full eight-input/output example is published in the inspected materials.
Synthetic interface cases below do not qualify as reproduction; status stays draft.
"""
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets

MANIFEST = json.loads((ROOT / 'skill.json').read_text())
ROWS = [
    ('current_smoking', '0', '1'), ('mental_sf12_score', '55', 'score'),
    ('cci_score', '1', 'score'), ('walk_trial1_s', '5', 's'),
    ('walk_trial2_s', '6', 's'), ('chair_stands_30s', '12', '1'),
    ('weight_kg', '65', 'kg'), ('hospital_stay_d', '2', 'd'),
]


def run(tmp_path, rows=ROWS, extra=()):
    path = tmp_path / 'measurements.csv'
    path.write_text('marker,value,unit\n' + '\n'.join(','.join(r) for r in rows))
    out = tmp_path / 'out'
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(path), '--age', '78', '--sex', 'female',
        '--hospital-window', '本人提供的基线前住院记录；统计窗口待核实',
        '--out', str(out), *extra], capture_output=True, text=True)
    return p, out


def test_fig1c_printed_coefficients():
    # Figure 1c, Beta column and explicit FMI formula. These are weights,
    # not a fabricated worked patient example.
    assert presets.WEIGHTS == {
        'age': 0.06, 'current_smoking': 0.578, 'mental_sf12_score': -0.008,
        'cci_score': 0.182, 'walking_speed': -1.247,
        'chair_stands_30s': -0.038, 'weight_kg': -0.01, 'hospital_stay_d': 0.053,
    }
    assert MANIFEST['validation']['status'] == 'draft'
    specs = {s['key']: s for s in MANIFEST['inputs']}
    assert {k: specs[k]['unit'] for k in presets.INPUT_UNITS} == presets.INPUT_UNITS


def test_synthetic_report_uses_the_printed_expression(tmp_path):
    p, out = run(tmp_path)
    assert p.returncode == 0, p.stderr
    result = json.loads((out / 'result.json').read_text())['outputs']
    # Independent Decimal evaluation of the printed formula on synthetic data.
    # No invented numeric expected FMI, and no claim of paper reproduction.
    d = Decimal
    expected = (d('0.06')*78 + d('0.578')*0 - d('0.008')*55
        + d('0.182')*1 - d('1.247')*((d(6)/5+d(6)/6)/2)
        - d('0.038')*12 - d('0.01')*65 + d('0.053')*2)
    assert result['fmi_formula_sum']['value'] == pytest.approx(float(expected))
    text = (out / 'report.md').read_text()
    assert text.index('论文卡片') < text.index('你的结果')
    assert '10.1038/s41467-026-75176-5' in text
    assert '尚未复现' in text and '住院史' in text and '边界' in text
    assert '死亡概率' in text


@pytest.mark.parametrize('key,value,unit', [
    ('weight_kg', '65', 'mg/dL'), ('weight_kg', '6500', 'kg'),
    ('current_smoking', '0.5', '1'), ('chair_stands_30s', '10.5', '1'),
    ('walk_trial1_s', '0', 's'),
])
def test_invalid_inputs_stop_without_stale_result(tmp_path, key, value, unit):
    p, out = run(tmp_path)
    assert p.returncode == 0
    rows = [(k,value,unit) if k == key else (k,v,u) for k,v,u in ROWS]
    p, out = run(tmp_path, rows)
    assert p.returncode == 3, p.stderr
    assert (out/'problems.json').exists()
    assert all(v['value'] is None for v in json.loads((out/'result.json').read_text())['outputs'].values())
    assert not (out/'levers.json').exists()
    assert '你的结果' not in (out/'report.md').read_text()
    assert '论文卡片' in (out/'report.md').read_text()


def test_missing_input_stops(tmp_path):
    p, out = run(tmp_path, ROWS[:-1])
    assert p.returncode == 3
    assert 'hospital_stay_d' in (out/'problems.json').read_text()


def test_unit_conversion_and_targets(tmp_path):
    targets = tmp_path/'targets.csv'
    targets.write_text('marker,value,unit\n体重,66,kg\n')
    rows = [(k,'65000','g') if k=='weight_kg' else (k,v,u) for k,v,u in ROWS]
    p, out = run(tmp_path, rows, ('--targets',str(targets)))
    assert p.returncode == 0, p.stderr
    levers = json.loads((out/'levers.json').read_text())
    # One kg difference: derivative equals the coefficient printed in Fig 1c.
    assert levers['levers'][0]['fmi_formula_sum_delta'] == pytest.approx(-0.01)
    assert levers['targets']['fmi_formula_sum_delta'] == pytest.approx(-0.01)
    assert levers['schema'] == 'longevity-levers/1'


@pytest.mark.parametrize('row', ['体重,65,mg/dL', 'unknown,1,1', 'hospital_stay_d,0,d', 'current_smoking,0.5,1'])
def test_bad_targets_are_not_silently_ignored(tmp_path,row):
    target=tmp_path/'targets.csv'
    target.write_text('marker,value,unit\n'+row+'\n')
    p,out=run(tmp_path,extra=('--targets',str(target)))
    assert p.returncode == 3
    assert (out/'problems.json').exists()
    assert not (out/'levers.json').exists()


def test_population_and_window_required(tmp_path):
    p,out=run(tmp_path,extra=('--sex','male'))
    assert p.returncode == 0
    assert '超出推导人群' in (out/'report.md').read_text()
    p,out=run(tmp_path,extra=('--hospital-window',''))
    assert p.returncode == 3
