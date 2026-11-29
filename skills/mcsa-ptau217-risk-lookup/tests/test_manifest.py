"""Expected values transcribed from Supplement 1, eTable 7 (PDF p.14), before implementation."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
RISK_KEYS = ('mci_5y_pct', 'dementia_5y_pct', 'mci_10y_pct', 'dementia_10y_pct')
# Original row order: biomarker, age, then female e4-, female e4+, male e4-, male e4+.
# Original column order: 5-year MCI, 5-year dementia, 10-year MCI, 10-year dementia.
PRINTED = [
    (2, '<0.5', 5, '<0.5'), (2, '<0.5', 6, 1), (3, '<0.5', 8, 1), (3, '<0.5', 9, 1),
    (5, '<0.5', 12, 2), (6, 1, 13, 3), (8, 1, 18, 4), (8, 1, 19, 5),
    (13, 2, 31, 6), (15, 2, 34, 8), (19, 3, 42, 12), (21, 4, 44, 13),
    (3, '<0.5', 8, 1), (3, '<0.5', 9, 1), (4, '<0.5', 10, 2), (4, '<0.5', 11, 2),
    (8, 1, 18, 4), (9, 1, 20, 6), (10, 2, 23, 7), (11, 2, 24, 8),
    (19, 3, 42, 12), (22, 4, 47, 15), (24, 6, 49, 17), (26, 6, 52, 19),
    (6, 1, 17, 5), (7, 1, 19, 6), (6, 1, 16, 5), (6, 1, 17, 5),
    (16, 4, 35, 16), (18, 5, 39, 19), (16, 4, 34, 15), (17, 4, 36, 17),
    (37, 13, 67, 34), (41, 16, 71, 40), (36, 12, 63, 30), (38, 13, 65, 33),
]


def measurements(ptau='0.324', carrier=0):
    return ('item,value,unit\n'
            f'ptau217_pg_ml,{ptau},pg/mL\napoe_e4_carrier,{carrier},1\n'
            'cognitively_unimpaired,1,1\nlumipulse_ruo_v2,1,1\n')


def run(tmp_path, text=None, age='75', sex='female', targets=None):
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--out', str(tmp_path / 'out')]
    for flag, val in [('--age', age), ('--sex', sex)]:
        if val is not None:
            args += [flag, val]
    for flag, name, data in [('--measurements', 'input.csv', text), ('--targets', 'target.csv', targets)]:
        if data is not None:
            path = tmp_path / name
            path.write_text(data, encoding='utf-8')
            args += [flag, str(path)]
    return subprocess.run(args, capture_output=True, text=True), tmp_path / 'out'


def outputs(out):
    return {k: v['value'] for k, v in json.loads((out / 'result.json').read_text())['outputs'].items()}


def test_etable7_all_printed_risks(tmp_path):
    i = 0
    for ptau in ('0.072', '0.124', '0.324'):
        for age in ('65', '75', '85'):
            for sex, carrier in [('female', 0), ('female', 1), ('male', 0), ('male', 1)]:
                proc, out = run(tmp_path, measurements(ptau, carrier), age, sex)
                assert proc.returncode == 0, proc.stderr
                got = outputs(out)
                assert tuple(got[k] for k in RISK_KEYS) == PRINTED[i]
                i += 1
    assert i == 36


def test_etable7_female_noncarrier_75_high(tmp_path):
    # Female ε4− | 0.324 | 75 | 16 (12, 21) | 4 (2, 6) | 35 (26, 43) | 16 (9, 23)
    proc, out = run(tmp_path, measurements('0.324', 0), '75', 'female')
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    for key, expected in zip(RISK_KEYS, [(16, 12, 21), (4, 2, 6), (35, 26, 43), (16, 9, 23)]):
        assert (got[key], got[key + '_ci_low'], got[key + '_ci_high']) == expected
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的查表结果')
    assert '边界:' in report and 'eTable 7' in report


def test_etable7_censored_values_preserved(tmp_path):
    proc, out = run(tmp_path, measurements('0.072'), '65')
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert got['dementia_5y_pct'] == '<0.5'
    assert got['dementia_5y_pct_ci_low'] == '<0.5'
    assert got['dementia_5y_pct_ci_high'] == '<0.5'
    assert got['dementia_10y_pct'] == '<0.5'
    assert got['dementia_10y_pct_ci_high'] == 1


def test_manifest_matches_presets():
    sys.path.insert(0, str(ROOT / 'scripts'))
    import presets
    manifest = json.loads((ROOT / 'skill.json').read_text())
    specs = {s['key']: s for s in manifest['inputs']}
    for key, (unit, bounds) in presets.INPUT_SPECS.items():
        assert (specs[key]['unit'], specs[key]['range']) == (unit, list(bounds))
    assert set(presets.OUTPUTS) == {s['key'] for s in manifest['outputs']}


@pytest.mark.parametrize('text,age,sex', [
    (None, '75', 'female'), (measurements(), None, 'female'), (measurements(), '75', None),
    (measurements(), '75', 'unknown'), (measurements(), 'nan', 'female'),
    (measurements(), '200', 'female'), (measurements(), '74', 'female'),
    (measurements(), '75.1', 'female'), (measurements('0.3'), '75', 'female'),
    (measurements('324'), '75', 'female'), (measurements('nan'), '75', 'female'),
    (measurements().replace('pg/mL', 'mmol/L'), '75', 'female'),
    (measurements().replace('ptau217_pg_ml', 'p-tau217').replace('pg/mL', ''), '75', 'female'),
    (measurements().replace('apoe_e4_carrier,0,1\n', ''), '75', 'female'),
    (measurements(carrier=2), '75', 'female'), (measurements(carrier=0.5), '75', 'female'),
    (measurements().replace('cognitively_unimpaired,1', 'cognitively_unimpaired,0'), '75', 'female'),
    (measurements().replace('lumipulse_ruo_v2,1', 'lumipulse_ruo_v2,0'), '75', 'female'),
    (measurements().replace('lumipulse_ruo_v2,1,1\n', ''), '75', 'female'),
    (measurements() + 'p-tau217,0.072,pg/mL\n', '75', 'female'),
    (measurements() + 'p-tau181,0.324,pg/mL\n', '75', 'female'),
])
def test_invalid_inputs_exit_3(tmp_path, text, age, sex):
    # Seed valid files to ensure an invalid rerun cannot expose stale risk results.
    assert run(tmp_path, measurements())[0].returncode == 0
    proc, out = run(tmp_path, text, age, sex)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert all(v is None for v in outputs(out).values())
    report = (out / 'report.md').read_text()
    assert '你的查表结果' not in report
    assert '论文卡片' in report and '边界:' in report
    assert not (out / 'levers.json').exists()


@pytest.mark.parametrize('lab,unit,value', [('血浆磷酸化tau217', 'ng/L', '0.324'), ('p-tau217', 'ng/mL', '0.000324')])
def test_aliases_and_exact_conversions(tmp_path, lab, unit, value):
    text = measurements().replace('ptau217_pg_ml,0.324,pg/mL', f'{lab},{value},{unit}')
    proc, out = run(tmp_path, text)
    assert proc.returncode == 0, proc.stderr
    assert outputs(out)['mci_10y_pct'] == 35


def test_targets_compare_only_printed_points(tmp_path):
    proc, out = run(tmp_path, measurements(), targets='item,value,unit\nptau217_pg_ml,0.072,pg/mL\n')
    assert proc.returncode == 0, proc.stderr
    data = json.loads((out / 'levers.json').read_text())
    assert data['schema'] == 'longevity-levers/1'
    assert data['targets']['outputs']['mci_10y_pct'] == 12
    assert data['targets']['delta_percentage_points']['mci_10y_pct'] == 12 - 35
    assert data['levers'][0]['delta_percentage_points']['mci_5y_pct'] == 5 - 16
    assert data['targets']['outputs']['dementia_5y_pct'] == '<0.5'
    assert data['targets']['delta_percentage_points']['dementia_5y_pct'] is None
    assert len(data['sensitivity']) == 6


@pytest.mark.parametrize('target', ['ptau217_pg_ml,0.1,pg/mL', 'apoe_e4_carrier,1,1',
                                     'age,65,a', 'lumipulse_ruo_v2,1,1', '', 'unknown,1,1'])
def test_unsupported_targets(tmp_path, target):
    proc, out = run(tmp_path, measurements(), targets='item,value,unit\n' + target + '\n')
    assert proc.returncode == 3, proc.stderr
    assert all(v is None for v in outputs(out).values())
