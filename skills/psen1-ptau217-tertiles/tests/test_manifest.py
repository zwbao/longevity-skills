"""Printed interval checks precede implementation; no individual worked example exists.

Results, 'Prognostic value of amyloid PET and plasma pTau217 in ADAD':
'<0.258 pg/mL, 0.258–0.476 pg/mL, and >0.476 pg/mL'.
Figure 4d labels these lower, middle, and upper tertiles. The boundary inputs
below are printed values, but do not constitute an independent worked example.
Other inputs are explicitly synthetic software checks, not paper examples.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets
from personal_report import classify

MANIFEST = json.loads((ROOT / 'skill.json').read_text())
CONTEXT = ('psen1_e280a_carrier', 'cognitively_unimpaired',
           'colombian_kindred_member', 'roche_second_generation_assay')


def test_printed_middle_interval_boundaries():
    assert classify(0.258) == 'middle'
    assert classify(0.476) == 'middle'


def run_report(tmp_path, value='0.258', unit='pg/mL', omit=None, override=None, age='40'):
    rows = [('pTau217', value, unit)]
    rows += [(k, str((override or {}).get(k, 1)), '1') for k in CONTEXT if k != omit]
    csv = tmp_path / 'input.csv'
    csv.write_text('item,value,unit\n' + '\n'.join(','.join(r) for r in rows) + '\n')
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(csv), '--out', str(out)]
    if age is not None:
        args += ['--age', age]
    result = subprocess.run(args, capture_output=True, text=True)
    return result, out


def test_manifest_constants_and_units():
    spec = {s['key']: s for s in MANIFEST['inputs']}
    assert spec[presets.PTAU_KEY]['unit'] == presets.PTAU_UNIT == 'pg/mL'
    assert spec[presets.PTAU_KEY]['range'] == list(presets.PTAU_RANGE)
    assert spec[presets.PTAU_KEY]['accept'] == {'ng/L': 1, 'ng/mL': 1000}
    assert presets.TERTILE_CUTOFFS == (0.258, 0.476)
    # Printed cohort context, not a personal probability or independent reproduction.
    assert presets.UPPER_COHORT_N == 52
    assert presets.UPPER_COHORT_FIVE_YEAR_PCT == 53.8
    assert MANIFEST['validation']['status'] == 'draft'


@pytest.mark.parametrize('value,unit,expected', [
    ('0.258', 'pg/mL', 'middle'), ('0.476', 'pg/mL', 'middle'),
    ('0.257', 'ng/L', 'lower'), ('0.477', 'pg/mL', 'upper'),
    ('0.000476', 'ng/mL', 'middle'),
    ('0.000258', 'ng/mL', 'middle'),
    ('0.476000001', 'pg/mL', 'upper'),
    ('0.257999999', 'pg/mL', 'lower'),
])
def test_cli_categories_and_units(tmp_path, value, unit, expected):
    result, out = run_report(tmp_path, value, unit)
    assert result.returncode == 0, result.stderr
    data = json.loads((out / 'result.json').read_text())['outputs']
    assert data['ptau217_tertile']['value'] == expected
    assert set(data) == {'ptau217_tertile'}
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的分层')
    assert '边界:' in report and '不是你的个人发病概率' in report
    assert not (out / 'problems.json').exists()


@pytest.mark.parametrize('kwargs', [
    {'unit': 'mg/dL'}, {'value': '-1'}, {'value': '1001'},
    {'value': 'NaN'}, {'value': 'abc'}, {'value': ''}, {'unit': ''},
    {'omit': 'psen1_e280a_carrier'},
    {'override': {'psen1_e280a_carrier': 0}},
    {'override': {'cognitively_unimpaired': 0}},
    {'override': {'colombian_kindred_member': 0}},
    {'override': {'roche_second_generation_assay': 0}},
    {'override': {'roche_second_generation_assay': 0.5}},
    {'age': None}, {'age': '29'}, {'age': '61'}, {'age': 'nan'}, {'age': 'abc'},
])
def test_invalid_or_missing_inputs_exit_three(tmp_path, kwargs):
    result, out = run_report(tmp_path, **kwargs)
    assert result.returncode == 3, result.stderr
    assert json.loads((out / 'problems.json').read_text())['problems']
    data = json.loads((out / 'result.json').read_text())['outputs']
    assert data['ptau217_tertile']['value'] is None
    report = (out / 'report.md').read_text()
    assert '你的分层' not in report
    assert '论文卡片' in report and '边界:' in report


def test_failed_rerun_clears_old_result(tmp_path):
    good, out = run_report(tmp_path, value='0.477')
    assert good.returncode == 0
    bad, _ = run_report(tmp_path, value='-1')
    assert bad.returncode == 3
    assert json.loads((out / 'result.json').read_text())['outputs']['ptau217_tertile']['value'] is None
    good, _ = run_report(tmp_path)
    assert good.returncode == 0 and not (out / 'problems.json').exists()


def test_missing_file_exit_three(tmp_path):
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(tmp_path / 'missing.csv'), '--age', '40',
        '--out', str(tmp_path / 'out')], capture_output=True)
    assert result.returncode == 3
    assert (tmp_path / 'out/problems.json').exists()
