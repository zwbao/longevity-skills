"""Printed normalization check; not an independent individual worked example."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets


def test_printed_normalization_anchor():
    # Methods / Exposure: mean walking PAEE 187 J/kg/min is scaled to the
    # absolute moderate cut-point 142 J/kg/min. Both numbers are printed.
    # This checks normalization only; validation remains draft.
    assert report.threshold(187) == pytest.approx(142, abs=1e-12)


def run(tmp_path, row='walking_paee_j_kg_min,187,J/kg/min\n', extra=()):
    path = tmp_path / 'measurements.csv'
    path.write_text('marker,value,unit\n' + row)
    return subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--measurements', str(path), '--out', str(tmp_path / 'out'),
                           *extra], capture_output=True, text=True)


def test_manifest_units():
    manifest = json.loads((ROOT / 'skill.json').read_text())
    assert {x['key']: x['unit'] for x in manifest['inputs']
            if x['from'] == 'measurements'} == presets.INPUT_UNITS
    assert manifest['validation']['status'] == 'draft'


def test_result_and_paper_card(tmp_path):
    assert run(tmp_path).returncode == 0
    out = tmp_path / 'out'
    result = json.loads((out / 'result.json').read_text())['outputs']
    assert result['relative_mvpa_cutpoint_j_kg_min']['value'] == pytest.approx(142)
    assert result['absolute_mvpa_cutpoint_j_kg_min']['value'] == 142
    text = (out / 'report.md').read_text()
    assert text.index('论文卡片') < text.index('你的强度切点')
    assert presets.BOUNDARY in text
    assert 'draft' in text


@pytest.mark.parametrize('row', [
    '', 'walking_paee_j_kg_min,187,mg/dL\n',
    'walking_paee_j_kg_min,0,J/kg/min\n',
    'walking_paee_j_kg_min,3001,J/kg/min\n',
    'walking_paee_j_kg_min,nan,J/kg/min\n',
    '常速步行PAEE,187,\n',
    '步数,187,1\n',
])
def test_invalid_missing_or_wrong_units(tmp_path, row):
    assert run(tmp_path).returncode == 0
    assert run(tmp_path, row).returncode == 3
    out = tmp_path / 'out'
    assert (out / 'problems.json').exists()
    assert not (out / 'result.json').exists()
    assert '你的强度切点' not in (out / 'report.md').read_text()
    assert presets.BOUNDARY in (out / 'report.md').read_text()


def test_alias_conversion(tmp_path):
    # Same printed calibration anchor, expressed using the SI kJ conversion.
    assert run(tmp_path, '常速步行PAEE,0.187,kJ/kg/min\n').returncode == 0
    result = json.loads((tmp_path / 'out/result.json').read_text())['outputs']
    assert result['relative_mvpa_cutpoint_j_kg_min']['value'] == pytest.approx(142)


def test_missing_file_and_invalid_age(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                           '--out', str(tmp_path / 'out')], capture_output=True)
    assert proc.returncode == 3
    assert run(tmp_path, extra=['--age', 'nan']).returncode == 3
