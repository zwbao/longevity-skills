"""Printed boundary classifications; additional CLI fixtures are synthetic."""
import json
import subprocess
import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets


def test_printed_boundary_classifications():
    # Table 1: T2 (≥0.231-<0.277), T3 (≥0.277).
    # Table S1: T2 (≥15.6-<18.8), T3 (≥18.8).
    # These are printed input-to-category mappings, not individual worked cases.
    assert report.classify_relative(0.231) == 2
    assert report.classify_relative(0.277) == 3
    assert report.classify_absolute(15.6) == 2
    assert report.classify_absolute(18.8) == 3


def run(tmp_path, rows='d3cr_muscle_mass_kg,15.6,kg\nbody_weight_kg,60,kg\n', extra=()):
    p = tmp_path / 'measurements.csv'
    p.write_text('marker,value,unit\n' + rows)
    return subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
        '--measurements', str(p), '--age', '84', '--sex', 'female',
        '--postmenopausal', 'yes', '--out', str(tmp_path / 'out'), *extra], capture_output=True, text=True)


def outputs(tmp_path):
    return {k:v['value'] for k,v in json.loads((tmp_path/'out/result.json').read_text())['outputs'].items()}


def test_manifest_and_normal_report(tmp_path):
    m=json.loads((ROOT/'skill.json').read_text())
    assert {i['key']:i['unit'] for i in m['inputs'] if i['from']=='measurements'} == presets.INPUT_UNITS
    assert run(tmp_path).returncode == 0
    assert outputs(tmp_path) == {'absolute_tertile':2, 'relative_tertile':2, 'relative_muscle_mass_ratio':0.26, 'relative_muscle_mass_percent':26.0}
    t=(tmp_path/'out/report.md').read_text()
    assert t.index('论文卡片') < t.index('你的结果')
    assert presets.BOUNDARY in t


@pytest.mark.parametrize('rows,extra', [
    ('d3cr_muscle_mass_kg,16,mg/dL\nbody_weight_kg,60,kg\n',()),
    ('d3cr_muscle_mass_kg,1600,kg\nbody_weight_kg,60,kg\n',()),
    ('body_weight_kg,60,kg\n',()),
    ('d3cr_muscle_mass_kg,nan,kg\nbody_weight_kg,60,kg\n',()),
    ('d3cr_muscle_mass_kg,60,kg\nbody_weight_kg,40,kg\n',()),
    ('DXA lean mass,16,kg\nbody_weight_kg,60,kg\n',()),
    ('d3cr_muscle_mass_kg,16,kg,extra\nbody_weight_kg,60,kg\n',()),
    ('d3cr_muscle_mass_kg,16,kg\nbody_weight_kg,60,kg\n',('--sex','male')),
    ('d3cr_muscle_mass_kg,16,kg\nbody_weight_kg,60,kg\n',('--postmenopausal','no')),
    ('d3cr_muscle_mass_kg,16,kg\nbody_weight_kg,60,kg\n',('--age','bad')),
])
def test_invalid_input(tmp_path,rows,extra):
    assert run(tmp_path,rows,extra).returncode == 3
    assert (tmp_path/'out/problems.json').exists()
    assert all(v is None for v in outputs(tmp_path).values())
    assert '论文卡片' in (tmp_path/'out/report.md').read_text()


def test_missing_arguments(tmp_path):
    p=subprocess.run([sys.executable,str(ROOT/'scripts/personal_report.py'),'--out',str(tmp_path/'out')])
    assert p.returncode == 3
    assert (tmp_path/'out/problems.json').exists()


def test_alias_conversion_and_cutpoint_precision(tmp_path):
    assert run(tmp_path,'D3Cr muscle mass,15600,g\n体重,60,kg\n').returncode == 0
    assert outputs(tmp_path)['absolute_tertile'] == 2
    assert run(tmp_path,'d3cr_muscle_mass_kg,16.632,kg\nbody_weight_kg,60,kg\n').returncode == 0
    assert outputs(tmp_path)['relative_tertile'] == 3  # synthetic ratio 0.2772, no display rounding
    assert report.classify_absolute(15.5999) == 1
    assert report.classify_relative(0.230999) == 1


def test_targets_and_stale_cleanup(tmp_path):
    p=tmp_path/'targets.csv';p.write_text('marker,value,unit\nd3cr_muscle_mass_kg,18.8,kg\n')
    assert run(tmp_path,extra=('--targets',str(p))).returncode == 0
    data=json.loads((tmp_path/'out/levers.json').read_text())
    assert data['targets']['absolute_tertile'] == 3
    assert len(data['sensitivity']) == 2
    assert '因果' in data['note_zh']
    assert run(tmp_path,'body_weight_kg,60,kg\n').returncode == 3
    assert not (tmp_path/'out/levers.json').exists()


def test_age_context(tmp_path):
    assert run(tmp_path,extra=('--age','70')).returncode == 0
    assert '超出研究年龄范围' in (tmp_path/'out/report.md').read_text()
