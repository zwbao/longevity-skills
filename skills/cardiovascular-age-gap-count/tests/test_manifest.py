"""Contract tests, NOT reproduction of a printed personal worked example.

The paper prints MAEs and a 0–4 count definition, but no paired personal
predicted ages / chronological ages / expected count. Synthetic boundary
fixtures below exercise that definition; validation must remain draft.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from personal_report import calculate
from presets import INPUT_UNITS, MAE_YEARS, MODALITIES


def test_printed_constants_and_draft_status():
    # Results: Deep learning captures age prediction across cardiovascular modalities.
    # These are printed cutoffs, not reproduced personal model outputs.
    assert MAE_YEARS == {'ecg': 5.91, 'cmr': 4.28, 'carotid': 5.71, 'fundus': 4.71}
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert manifest['validation']['status'] == 'draft'
    assert manifest['validation']['gap_zh'].startswith('预印本，未经同行评审')
    assert {i['key']: i['unit'] for i in manifest['inputs'] if 'unit' in i} == INPUT_UNITS


def boundary_values():
    # Synthetic ages chosen to expose float cancellation at exact cutoffs.
    return {
        'ecg_age_years': 65.91, 'ecg_chronological_age_years': 60,
        'cmr_age_years': 64.28, 'cmr_chronological_age_years': 60,
        'carotid_age_years': 65.71, 'carotid_chronological_age_years': 60,
        'fundus_age_years': 64.71, 'fundus_chronological_age_years': 60,
    }


def test_strict_threshold_and_count_definition():
    values = boundary_values()
    result = calculate(values)
    # Methods explicitly defines strict greater-than and count range 0 to 4.
    assert result['accelerated_count'] == 0
    for modality in MODALITIES:
        assert result[f'{modality}_gap_years'] == MAE_YEARS[modality]
        assert result[f'{modality}_accelerated'] == 0
    above = dict(values)
    for modality in MODALITIES:
        above[f'{modality}_age_years'] += 0.01
    assert calculate(above)['accelerated_count'] == 4


def test_modality_ages_and_independence():
    values = boundary_values()
    values['fundus_chronological_age_years'] = 58
    result = calculate(values)
    assert result['fundus_accelerated'] == 1
    assert result['accelerated_count'] == sum(result[f'{m}_accelerated'] for m in MODALITIES)
    for modality in ('ecg', 'cmr', 'carotid'):
        assert result[f'{modality}_accelerated'] == 0
    # Matched shifts in acquisition age and model age leave BAG invariant.
    shifted = {k: v + 1 for k, v in values.items()}
    assert calculate(shifted) == result


def run_cli(tmp_path, updates=None, omit=(), extra=(), age=None, sex=None):
    values = boundary_values()
    values.update(updates or {})
    source = tmp_path / 'measurements.csv'
    with source.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['marker', 'value', 'unit'])
        for key, value in values.items():
            if key not in omit:
                writer.writerow([key, *(value if isinstance(value, tuple) else (value, 'a'))])
        writer.writerows(extra)
    out = tmp_path / 'out'
    args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
            '--measurements', str(source), '--out', str(out)]
    if age is not None:
        args += ['--age', age]
    if sex is not None:
        args += ['--sex', sex]
    return subprocess.run(args, capture_output=True, text=True), out


def test_result_and_paper_card(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / 'result.json').read_text())['outputs']
    assert outputs['accelerated_count']['value'] == 0
    assert outputs['ecg_gap_years']['value'] == 5.91
    report = (out / 'report.md').read_text()
    assert report.index('论文卡片') < report.index('你的结果')
    assert '预印本，未经同行评审' in report
    assert '边界:' in report and '不能据此开始或停用药物' in report
    assert '本研究模型' in report


@pytest.mark.parametrize('updates,omit,extra,age,sex', [
    ({'ecg_age_years': (65.91, 'mg/L')}, (), (), None, None),
    ({'cmr_age_years': 1000}, (), (), None, None),
    ({'carotid_age_years': 'nan'}, (), (), None, None),
    ({'fundus_age_years': 'inf'}, (), (), None, None),
    ({}, ('ecg_age_years',), (), None, None),
    ({}, ('fundus_chronological_age_years',), (), None, None),
    ({}, (), [('ECG age', 80, 'a')], None, None),
    ({}, (), [('other_clock', 60, 'a')], None, None),
    ({}, (), (), 'nan', None),
    ({}, (), (), '0', None),
    ({}, (), (), None, 'unknown'),
    ({'ecg_chronological_age_years': (60, 'kg')}, (), (), '60', None),
])
def test_input_errors_exit3_clear_stale(tmp_path, updates, omit, extra, age, sex):
    assert run_cli(tmp_path)[0].returncode == 0
    proc, out = run_cli(tmp_path, updates, omit, extra, age, sex)
    assert proc.returncode == 3, proc.stderr
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    report = (out / 'report.md').read_text()
    assert '这次没有计算' in report and '论文卡片' in report and '边界:' in report
    assert '你的结果' not in report


def test_same_visit_age_fallback_and_aliases(tmp_path):
    proc, out = run_cli(tmp_path, omit=tuple(boundary_values()), age='60', sex='女',
                       extra=[('ECG age', 65.91, 'years'), ('CMR age', 64.28, '岁'),
                              ('颈动脉超声模型年龄', 65.71, 'a'), ('Fundus age', 64.71, 'a')])
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['accelerated_count']['value'] == 0
    assert '共用实足年龄' in (out / 'report.md').read_text()


def test_month_conversion(tmp_path):
    proc, out = run_cli(tmp_path, updates={'ecg_chronological_age_years': (720, 'mo')})
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / 'result.json').read_text())['outputs']['ecg_gap_years']['value'] == 5.91


def test_missing_file(tmp_path):
    out = tmp_path / 'out'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(tmp_path / 'absent.csv'), '--out', str(out)])
    assert proc.returncode == 3
    assert (out / 'problems.json').exists()
