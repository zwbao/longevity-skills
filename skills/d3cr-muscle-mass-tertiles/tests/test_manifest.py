"""Printed interval endpoints; synthetic arithmetic fixtures are not paper cases.

Table S1: T2 (≥15.6-<18.8, n=794), T3 (≥18.8, n=794).
Table 1: T2 (≥0.231-< 0.277, n=794), T3 (≥0.277, n=794).
No individual mass + weight -> output example is printed; validation stays draft.
"""
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets


def test_printed_interval_endpoints():
    assert report.tertile(Decimal('15.6'), presets.ABSOLUTE_CUTS) == 2
    assert report.tertile(Decimal('18.8'), presets.ABSOLUTE_CUTS) == 3
    assert report.tertile(Decimal('0.231'), presets.RELATIVE_CUTS) == 2
    assert report.tertile(Decimal('0.277'), presets.RELATIVE_CUTS) == 3


def test_manifest_matches_presets():
    m = json.loads((ROOT / 'skill.json').read_text())
    assert {x['key']: x['unit'] for x in m['inputs'] if x['from'] == 'measurements'} == presets.INPUT_UNITS
    assert list(map(float, presets.ABSOLUTE_CUTS)) == [15.6, 18.8]
    assert list(map(float, presets.RELATIVE_CUTS)) == [0.231, 0.277]
    assert m['validation']['status'] == 'draft'


def run(tmp_path, rows='d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', extra=()):
    p = tmp_path / 'measurements.csv'
    p.write_text('marker,value,unit\n' + rows)
    return subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(p), '--age', '84', '--sex', 'female',
        '--postmenopausal', 'yes', '--out', str(tmp_path / 'out'), *extra],
        capture_output=True, text=True)


def outputs(tmp_path):
    return {k: v['value'] for k, v in json.loads((tmp_path / 'out/result.json').read_text())['outputs'].items()}


def test_normal_report(tmp_path):
    # Synthetic inputs; 15.6 / 60 = 0.26 is arithmetic, not a published patient.
    assert run(tmp_path).returncode == 0
    assert outputs(tmp_path) == {'d3cr_body_weight_ratio': 0.26, 'd3cr_body_weight_percent': 26.0,
                                'absolute_tertile': 2, 'relative_tertile': 2}
    s = (tmp_path / 'out/report.md').read_text()
    assert s.index('论文卡片') < s.index('你的结果')
    assert presets.BOUNDARY in s and '边界:' in s
    assert '仍在验证' in s


@pytest.mark.parametrize('mass,weight,absolute,relative', [
    ('15.599', '100', 1, 1), ('15.6', '100', 2, 1), ('18.8', '100', 3, 1),
    ('23.1', '100', 3, 2), ('27.7', '100', 3, 3), ('23.0999', '100', 3, 1),
    ('27.6999', '100', 3, 2),
])
def test_separate_groups_and_exact_boundaries(tmp_path, mass, weight, absolute, relative):
    assert run(tmp_path, f'd3cr_muscle_mass_kg,{mass},kg\nbody_weight_kg,{weight},kg\n').returncode == 0
    assert outputs(tmp_path)['absolute_tertile'] == absolute
    assert outputs(tmp_path)['relative_tertile'] == relative


def test_alias_and_unit_conversion(tmp_path):
    assert run(tmp_path, 'D3Cr肌肉量,15600,g\n体重,60000,g\n').returncode == 0
    assert outputs(tmp_path)['d3cr_body_weight_ratio'] == 0.26


@pytest.mark.parametrize('rows,extra', [
    ('d3cr_muscle_mass_kg,15.6,cm\nbody_weight_kg,60,kg\n', ()),
    ('d3cr_muscle_mass_kg,15600,kg\nbody_weight_kg,60,kg\n', ()),
    ('body_weight_kg,60,kg\n', ()),
    ('d3cr_muscle_mass_kg,15.6,kg\n', ()),
    ('d3cr_muscle_mass_kg,nan,kg\nbody_weight_kg,60,kg\n', ()),
    ('d3cr_muscle_mass_kg,65,kg\nbody_weight_kg,60,kg\n', ()),
    ('d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,0,kg\n', ()),
    ('d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', ('--sex', 'male')),
    ('d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', ('--postmenopausal', 'no')),
    ('d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', ('--age', 'bad')),
    ('d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', ('--age', 'nan')),
])
def test_invalid_inputs_exit_three(tmp_path, rows, extra):
    assert run(tmp_path, rows, extra).returncode == 3
    assert (tmp_path / 'out/problems.json').exists()
    assert not (tmp_path / 'out/result.json').exists()
    s = (tmp_path / 'out/report.md').read_text()
    assert '你的结果' not in s and '论文卡片' in s and presets.BOUNDARY in s


def test_missing_arguments(tmp_path):
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'), '--out', str(tmp_path / 'out')])
    assert p.returncode == 3
    problems = json.loads((tmp_path / 'out/problems.json').read_text())['problems']
    assert {p['key'] for p in problems} >= {'d3cr_muscle_mass_kg', 'body_weight_kg', 'age', 'sex', 'postmenopausal'}


def test_population_warning_and_stale_cleanup(tmp_path):
    assert run(tmp_path, extra=('--age', '65')).returncode == 0
    assert '超出研究观察年龄' in (tmp_path / 'out/report.md').read_text()
    assert run(tmp_path, 'body_weight_kg,60,kg\n').returncode == 3
    assert not (tmp_path / 'out/result.json').exists()
    assert run(tmp_path).returncode == 0
    assert not (tmp_path / 'out/problems.json').exists()
