"""Paper expectations transcribed before implementation.

Table 4 supplies CATEGORY profiles (not exact patient measurements), scores,
and percentages. Those categories are passed unchanged to the scoring core.
Table 2 checks numerical classification separately. CLI fixtures use illustrative
measurements inside the printed categories; they are not printed patient records.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets

# Table 4, p.738, columns low / intermediate / high, each Model 1 / Model 2.
PROFILES = [
    dict(age='lt47', education_years='ge10', sex='female', sbp_mmhg='le140',
         bmi_kg_m2='le30', total_cholesterol_mmol_l='le6.5', physical_activity_active='active', apoe_e4_carrier='non_e4'),
    dict(age='47to53', education_years='7to9', sex='female', sbp_mmhg='gt140',
         bmi_kg_m2='le30', total_cholesterol_mmol_l='gt6.5', physical_activity_active='inactive', apoe_e4_carrier='non_e4'),
    dict(age='gt53', education_years='le6', sex='male', sbp_mmhg='gt140',
         bmi_kg_m2='gt30', total_cholesterol_mmol_l='gt6.5', physical_activity_active='inactive', apoe_e4_carrier='e4'),
]


@pytest.mark.parametrize('profile,model,score,risk', [
    (PROFILES[0], 1, 0, 0.13), (PROFILES[0], 2, 0, 0.09),
    (PROFILES[1], 1, 10, 6.91), (PROFILES[1], 2, 10, 4.06),
    (PROFILES[2], 1, 15, 35.55), (PROFILES[2], 2, 18, 48.93),
])
def test_table4_printed_profiles(profile, model, score, risk):
    result = report.compute_categories(profile, model)
    assert result['total_score'] == score
    # Percentages printed to 0.01%; tolerance is half the last printed digit.
    assert result['dementia_20y_pct'] == pytest.approx(risk, abs=0.005)


@pytest.mark.parametrize('model,lo,hi,pct', [
    (1, 0, 5, 1.0), (1, 6, 7, 1.9), (1, 8, 9, 4.2),
    (1, 10, 11, 7.4), (1, 12, 15, 16.4),
    (2, 0, 5, 0.3), (2, 6, 8, 1.7), (2, 9, 10, 4.6),
    (2, 11, 12, 4.4), (2, 13, 18, 16.3),
])
def test_table3_printed_lookup(model, lo, hi, pct):
    for score in range(lo, hi + 1):
        assert report.lookup(score, model) == (f'{lo}–{hi}', pct)


@pytest.mark.parametrize('key,value,category,p1,p2', [
    ('age', 47, '47to53', 3, 3), ('age', 53, '47to53', 3, 3),
    ('age', 54, 'gt53', 4, 5), ('age', 46, 'lt47', 0, 0),
    ('education_years', 10, 'ge10', 0, 0), ('education_years', 7, '7to9', 2, 3),
    ('education_years', 9, '7to9', 2, 3), ('education_years', 6, 'le6', 3, 4),
    ('education_years', 0, 'le6', 3, 4),
    ('sbp_mmhg', 140, 'le140', 0, 0), ('sbp_mmhg', 140.01, 'gt140', 2, 2),
    ('bmi_kg_m2', 30, 'le30', 0, 0), ('bmi_kg_m2', 30.01, 'gt30', 2, 2),
    ('total_cholesterol_mmol_l', 6.5, 'le6.5', 0, 0),
    ('total_cholesterol_mmol_l', 6.51, 'gt6.5', 2, 1),
    ('sex', 0, 'female', 0, 0), ('sex', 1, 'male', 1, 1),
    ('physical_activity_active', 1, 'active', 0, 0),
    ('physical_activity_active', 0, 'inactive', 1, 1),
    ('apoe_e4_carrier', 0, 'non_e4', 0, 0), ('apoe_e4_carrier', 1, 'e4', 0, 2),
])
def test_table2_points_and_boundaries(key, value, category, p1, p2):
    assert report.classify(key, value) == category
    assert report.points(key, value, 1) == p1
    assert report.points(key, value, 2) == p2


ROWS = [('受教育年数', 9, 'a'), ('SBP', 150, 'mmHg'), ('BMI', 30, 'kg/m^2'),
        ('总胆固醇', 7, 'mmol/L'), ('physical_activity_active', 0, '1')]
FLAGS = ['--age', '53', '--sex', 'female']


def csv_file(path, rows):
    path.write_text('marker,value,unit\n' + '\n'.join(','.join(map(str, r)) for r in rows) + '\n')
    return path


def run(tmp_path, rows=None, flags=None, targets=None):
    source = csv_file(tmp_path / 'measurements.csv', ROWS if rows is None else rows)
    args = ['--measurements', str(source), *(FLAGS if flags is None else flags), '--out', str(tmp_path / 'out')]
    if targets is not None:
        args += ['--targets', str(csv_file(tmp_path / 'targets.csv', targets))]
    return report.main(args)


def result(tmp_path):
    return {k: v['value'] for k, v in json.loads((tmp_path / 'out/result.json').read_text())['outputs'].items()}


def test_manifest_contract():
    m = json.loads((ROOT / 'skill.json').read_text())
    assert {s['key']: s['unit'] for s in m['inputs']} == presets.INPUT_UNITS
    assert {s['key']: tuple(s['range']) for s in m['inputs']} == presets.INPUT_RANGES
    assert m['population']['age_years'] == [39, 64]
    assert {s['key'] for s in m['outputs']} == set(report.compute_categories(PROFILES[0], 1))


def test_cli_table4_intermediate_and_paper_card(tmp_path):
    assert run(tmp_path) == 0
    r = result(tmp_path)
    assert r['total_score'] == 10
    assert r['dementia_20y_pct'] == pytest.approx(6.91, abs=.005)
    assert r['group_observed_pct'] == 7.4
    text = (tmp_path / 'out/report.md').read_text()
    assert text.index('论文卡片') < text.index('你的评分')
    assert presets.BOUNDARY in text and '边界：' in text
    assert '分组观察' in text and '存活' in text
    assert not (tmp_path / 'out/problems.json').exists()
    levers = json.loads((tmp_path / 'out/levers.json').read_text())
    assert len(levers['sensitivity']) == 7 and 'targets' not in levers


def test_apoe_model_uses_its_own_weights(tmp_path):
    assert run(tmp_path, ROWS + [('APOE ε4携带', 0, '1')], FLAGS + ['--model', '2']) == 0
    r = result(tmp_path)
    assert r['total_score'] == 10
    assert r['dementia_20y_pct'] == pytest.approx(4.06, abs=.005)
    assert r['group_observed_pct'] == 4.6
    assert r['education_years_points'] == 3 and r['total_cholesterol_mmol_l_points'] == 1


def test_aliases_and_unit_conversion(tmp_path):
    rows = [('education', 9, 'a'), ('收缩压', 150 / 7.500617, 'kPa'), ('体质指数', 30, 'kg/m²'),
            ('TC', 7 / (10 / 386.65), 'mg/dL'), ('physical_activity_active', 0, '1')]
    assert run(tmp_path, rows) == 0
    assert result(tmp_path)['dementia_20y_pct'] == pytest.approx(6.91, abs=.005)


@pytest.mark.parametrize('rows,flags', [
    ([('受教育年数', 9, 'mg/dL'), *ROWS[1:]], FLAGS),
    ([*ROWS[:3], ('TC', 7, ''), ROWS[4]], FLAGS),
    ([*ROWS[:3], ('TC', 700, 'mmol/L'), ROWS[4]], FLAGS),
    (ROWS[:-1], FLAGS), ([*ROWS[:-1], ('physical_activity_active', .5, '1')], FLAGS),
    ([('education', 6.5, 'a'), *ROWS[1:]], FLAGS),
    ([*ROWS, ('SBP', 100, 'mmHg')], FLAGS),
    ([*ROWS[:3], ('TC', 'nan', 'mmol/L'), ROWS[4]], FLAGS),
    (ROWS, []), (ROWS, ['--age', '38', '--sex', 'female']),
    (ROWS, ['--age', '65', '--sex', 'female']),
    (ROWS, ['--age', '53.5', '--sex', 'female']),
    (ROWS, ['--age', 'oops', '--sex', 'female']),
    (ROWS, ['--age', 'nan', '--sex', 'female']),
    (ROWS, ['--age', '53', '--sex', 'unknown']),
    (ROWS, FLAGS + ['--model', '2']), (ROWS, FLAGS + ['--model', '3']),
    (ROWS + [('apoe_e4_carrier', .5, '1')], FLAGS + ['--model', '2']),
])
def test_input_problems_exit3_and_remove_stale_outputs(tmp_path, rows, flags):
    assert run(tmp_path) == 0
    assert run(tmp_path, rows, flags) == 3
    assert json.loads((tmp_path / 'out/problems.json').read_text())['problems']
    assert not (tmp_path / 'out/result.json').exists()
    assert not (tmp_path / 'out/levers.json').exists()
    text = (tmp_path / 'out/report.md').read_text()
    assert '这次没有计算' in text and '你的评分' not in text
    assert text.index('论文卡片') < text.index('输入没有通过检查')
    assert presets.BOUNDARY in text


@pytest.mark.parametrize('targets', [
    [('SBP', 120, 'mg/L')], [('BMI', 100, 'kg/m^2')], [('age', 45, 'a')],
    [('education', 10, 'a')], [('apoe_e4_carrier', 0, '1')],
    [('physical_activity_active', .5, '1')], [('typo', 20, '1')], [],
])
def test_invalid_targets_exit3(tmp_path, targets):
    assert run(tmp_path, targets=targets) == 3
    assert not (tmp_path / 'out/result.json').exists()


def test_targets_and_discrete_sensitivity(tmp_path):
    assert run(tmp_path, targets=[('SBP', 140, 'mmHg'), ('TC', 6.5, 'mmol/L'), ('physical_activity_active', 1, '1')]) == 0
    d = json.loads((tmp_path / 'out/levers.json').read_text())
    # Changes from Table 2: SBP 2→0, TC 2→0, activity 1→0.
    assert {x['key']: x['score_delta'] for x in d['levers']} == {
        'sbp_mmhg': -2, 'total_cholesterol_mmol_l': -2, 'physical_activity_active': -1}
    assert d['targets']['total_score'] == 3 + 2
    assert d['targets']['group_observed_pct'] == 1.0  # Table 3, score 0–5.
    assert d['targets']['score_delta'] == -5
    sbp = next(x for x in d['sensitivity'] if x['key'] == 'sbp_mmhg')
    assert sbp['score_delta'] == 0
    assert sbp['cutoff'] == 140 and sbp['higher_side'] == '>'
    assert all(x['not_a_target'] for x in d['sensitivity'] if x['key'] in ('age', 'sex', 'education_years'))
    assert '不等于' in d['note_zh']


def test_bad_files_exit3(tmp_path):
    assert report.main(['--measurements', str(tmp_path / 'missing.csv'), *FLAGS, '--out', str(tmp_path / 'out')]) == 3
    p = tmp_path / 'bad.csv'
    p.write_text('marker,value,unit\nSBP,150,mmHg,extra\n')
    assert report.main(['--measurements', str(p), *FLAGS, '--out', str(tmp_path / 'out')]) == 3
