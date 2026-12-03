"""Formula/IO checks only; no printed z-score example exists.

Figure 2 A-F prints (sex, age, PF0T in semitones):
(female,20,0.06), (female,59,0.20), (female,57,0.25),
(male,24,0.07), (male,46,0.23), (male,85,0.47).
It does NOT print their z-scores. Expected expressions below substitute the
printed Results coefficients directly, not values copied from our program.
These engineering checks do not qualify as reproduced paper examples.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets

MANIFEST = json.loads((ROOT / 'skill.json').read_text())


def run(tmp_path, rows='pf0t_semitones,0.06,score\n', age='20', sex='female', protocol='dysan-sustained-a'):
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'), '--out', str(tmp_path / 'out')]
    if rows is not None:
        path = tmp_path / 'measurements.csv'
        path.write_text('marker,value,unit\n' + rows)
        args += ['--measurements', str(path)]
    for flag, value in [('--age', age), ('--sex', sex), ('--protocol', protocol)]:
        if value is not None:
            args += [flag, value]
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, tmp_path / 'out'


def test_manifest_and_printed_constants():
    specs = {x['key']: x for x in MANIFEST['inputs']}
    assert specs['pf0t_semitones']['unit'] == presets.INPUT_UNIT == 'score'
    assert specs['pf0t_semitones']['range'] == list(presets.PF0T_RANGE)
    assert specs['age']['unit'] == 'a'
    assert specs['age']['range'] == list(presets.AGE_RANGE)
    assert presets.PARAMETERS['male'] == (-2.5322, 0.0146, 0.4011)
    assert presets.PARAMETERS['female'] == (-2.8582, 0.0191, 0.4759)
    assert presets.UPPER_REFERENCE_Z == 1.65
    assert MANIFEST['validation']['status'] == 'draft'
    assert MANIFEST['inputs_status'] == 'draft'


@pytest.mark.parametrize('sex,age,pf0t,b0,b1,sd', [
    ('female',20,0.06,-2.8582,0.0191,0.4759),
    ('female',59,0.20,-2.8582,0.0191,0.4759),
    ('female',57,0.25,-2.8582,0.0191,0.4759),
    ('male',24,0.07,-2.5322,0.0146,0.4011),
    ('male',46,0.23,-2.5322,0.0146,0.4011),
    ('male',85,0.47,-2.5322,0.0146,0.4011),
])
def test_printed_figure_inputs_formula_only(tmp_path, sex, age, pf0t, b0, b1, sd):
    proc, out = run(tmp_path, f'pf0t_semitones,{pf0t},score\n', str(age), sex)
    assert proc.returncode == 0, proc.stderr
    values = json.loads((out / 'result.json').read_text())['outputs']
    # Independent equation checks, NOT a paper-printed expected z-score.
    assert values['pf0t_z_score']['value'] == pytest.approx((math.log(pf0t) - b0 - b1 * age) / sd)
    assert values['reference_pf0t_semitones']['value'] == pytest.approx(math.exp(b0 + b1 * age))
    report = (out / 'report.md').read_text()
    assert report.index('## 论文卡片') < report.index('## 你的结果')
    assert '暂定' in report and '半音' in report
    assert report.rstrip().endswith(presets.BOUNDARY)


@pytest.mark.parametrize('rows,age,sex,protocol', [
    (None,'20','female','dysan-sustained-a'),
    ('PAT,10,%\n','20','female','dysan-sustained-a'),
    ('PF0T,0.06,Hz\n','20','female','dysan-sustained-a'),
    ('PF0T,0.06,%\n','20','female','dysan-sustained-a'),
    ('PF0T,0.06,\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,25,score\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,0,score\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,-1,score\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,nan,score\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\npf0t_semitones,0.2,score\n','20','female','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n',None,'female','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','nan','female','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','95','male','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','19','female','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','20',None,'dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','20','unknown','dysan-sustained-a'),
    ('pf0t_semitones,0.06,score\n','20','female',None),
    ('pf0t_semitones,0.06,score\n','20','female','jitter'),
])
def test_invalid_input_exits_three(tmp_path, rows, age, sex, protocol):
    proc, out = run(tmp_path, rows, age, sex, protocol)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    assert all(v['value'] is None for v in json.loads((out / 'result.json').read_text())['outputs'].values())
    report = (out / 'report.md').read_text()
    assert '## 论文卡片' in report and '## 你的结果' not in report
    assert report.rstrip().endswith(presets.BOUNDARY)


def test_aliases_and_stale_output(tmp_path):
    proc, out = run(tmp_path)
    baseline = json.loads((out / 'result.json').read_text())
    proc, out = run(tmp_path, '基频震颤突出度,0.06,score\n')
    assert proc.returncode == 0
    assert json.loads((out / 'result.json').read_text()) == baseline
    proc, out = run(tmp_path, 'PF0T,0,score\n')
    assert proc.returncode == 3
    assert all(v['value'] is None for v in json.loads((out / 'result.json').read_text())['outputs'].values())
    proc, out = run(tmp_path)
    assert proc.returncode == 0
    assert not (out / 'problems.json').exists()


def test_reference_boundary_definition():
    # Printed cut-off; no claim that this is an example of the full model.
    assert presets.classify(1.65) == 'not_above_reference'
    assert presets.classify(math.nextafter(1.65, math.inf)) == 'above_reference'
    assert presets.classify(math.nextafter(1.65, -math.inf)) == 'not_above_reference'
