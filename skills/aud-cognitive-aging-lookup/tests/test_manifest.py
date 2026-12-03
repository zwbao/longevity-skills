"""Expected values transcribed from Hartz et al. (2026), Table 3, before code.

Baseline Age / Estimated cognitive aging equivalent to AUD [95% CI].
These are direct table lookups, not reproduction of the original fitted model.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PRINTED = [
    (45, 0.5, -5.9, 6.9), (50, 2.7, -3.2, 8.6),
    (55, 4.9, -1.4, 11.2), (60, 7.1, -0.5, 14.7),
    (65, 9.3, 0.0, 18.7), (70, 11.5, 0.2, 22.9),
    (75, 13.8, 0.2, 27.3),
]


def run(tmp_path, text='item,value,unit\nlifetime_aud,1,1\n', age='60', extra=()):
    args = [sys.executable, str(ROOT/'scripts/personal_report.py'),
            '--out', str(tmp_path/'out')]
    if text is not None:
        path = tmp_path/'input.csv'
        path.write_text(text, encoding='utf-8')
        args += ['--measurements', str(path)]
    if age is not None:
        args += ['--age', str(age)]
    return subprocess.run(args+list(extra), capture_output=True, text=True), tmp_path/'out'


def outputs(out):
    return {k: v['value'] for k, v in json.loads((out/'result.json').read_text())['outputs'].items()}


@pytest.mark.parametrize('age,estimate,lower,upper', PRINTED)
def test_table_3_printed_rows(tmp_path, age, estimate, lower, upper):
    proc, out = run(tmp_path, age=age)
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert (got['equivalent_years'], got['ci_lower_years'], got['ci_upper_years']) == (estimate, lower, upper)
    assert got['age_years'] == age
    report = (out/'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的查表结果')
    assert '预印本，未经同行评审' in report
    assert '边界:' in report and '不是个人脑龄' in report
    assert '个人预测区间' in report


def test_manifest_matches_presets():
    sys.path.insert(0, str(ROOT/'scripts'))
    import presets
    manifest = json.loads((ROOT/'skill.json').read_text())
    specs = {s['key']: s for s in manifest['inputs']}
    for key, (unit, bounds) in presets.INPUT_SPECS.items():
        assert (specs[key]['unit'], specs[key]['range']) == (unit, list(bounds))
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')
    assert manifest['validation']['examples']


@pytest.mark.parametrize('text,age', [
    (None, '60'), ('item,value,unit\n', '60'),
    ('item,value,unit\nlifetime_aud,1,mg/dL\n', '60'),
    ('item,value,unit\nlifetime_aud,2,1\n', '60'),
    ('item,value,unit\nlifetime_aud,0.5,1\n', '60'),
    ('item,value,unit\nlifetime_aud,nan,1\n', '60'),
    ('item,value,unit\nlifetime_aud,unknown,1\n', '60'),
    ('item,value,unit\nlifetime_aud,1,1\n', None),
    ('item,value,unit\nlifetime_aud,1,1\n', 'nan'),
    ('item,value,unit\nlifetime_aud,1,1\n', '200'),
    ('item,value,unit\nlifetime_aud,1,1\n', '61'),
    ('item,value,unit\nlifetime_aud,1,1\n', '60.1'),
    ('item,value,unit\nlifetime_aud,1,1\ncurrent_drinking,0,1\n', '60'),
    ('item,value,unit\nlifetime_aud,1,1\n终生AUD史,0,1\n', '60'),
])
def test_invalid_inputs_exit_3(tmp_path, text, age):
    # First create a valid result: invalid reruns must not leave it behind.
    assert run(tmp_path)[0].returncode == 0
    proc, out = run(tmp_path, text, age)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out/'problems.json').read_text())['problems']
    assert all(v is None for v in outputs(out).values())
    report = (out/'report.md').read_text()
    assert '论文卡片' in report and '边界:' in report
    assert '你的查表结果' not in report


def test_reference_and_alias(tmp_path):
    proc, out = run(tmp_path, 'item,value,unit\n终生AUD史,0,1\n')
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert got['equivalent_years'] == 0
    assert got['ci_lower_years'] is None and got['ci_upper_years'] is None
    assert '参照定义' in (out/'report.md').read_text()
    assert not (out/'levers.json').exists()


def test_bad_file_and_sex(tmp_path):
    proc, out = run(tmp_path, extra=('--measurements', str(tmp_path/'absent.csv')))
    assert proc.returncode == 3
    proc, out = run(tmp_path, extra=('--sex', 'unknown'))
    assert proc.returncode == 3
    proc, out = run(tmp_path, extra=('--sex', 'female'))
    assert proc.returncode == 0
    assert outputs(out)['equivalent_years'] == 7.1
