"""Input contract, printed contrasts through the CLI, and scenario boundaries."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
from presets import MODELS, GATEWAY, HRS, BOUNDARY


def csv_file(tmp_path, name, rows):
    path = tmp_path / name
    path.write_text('marker,value,unit\n' + '\n'.join(','.join(map(str, r)) for r in rows) + '\n')
    return path


def run(tmp_path, model='gateway-charls', current=None, reference=None, targets=None, extra=()):
    base = [('age_years',65,'a'),('female',0,'1'),('smoking_status',2,'1')]
    if model.startswith('hrs-'):
        base += [('bmi_kg_m2',30,'kg/m^2'),('education',1,'1')]
    a = csv_file(tmp_path, 'current.csv', base if current is None else current)
    b = csv_file(tmp_path, 'reference.csv', base if reference is None else reference)
    args = ['--measurements',str(a),'--reference',str(b),'--model',model,'--diabetes','1','--out',str(tmp_path/'out')]
    if targets is not None:
        t = csv_file(tmp_path, 'targets.csv', targets)
        args += ['--targets',str(t)]
    return report.main(args + list(extra))


def test_chinese_aliases_age_conversion_and_report(tmp_path):
    rows = [('年龄',780,'mo'),('女性',1,'1'),('吸烟状态',2,'1')]
    assert run(tmp_path, current=rows) == 0
    out = tmp_path/'out'
    result = json.loads((out/'result.json').read_text())
    # S11 CHARLS Female OR, all other terms cancel.
    assert result['outputs']['relative_odds_ratio']['value'] == pytest.approx(1.643)
    text = (out/'report.md').read_text()
    assert text.index('10.64898/2026.11.24.26368865') < text.index('目标分组')
    assert BOUNDARY in text
    assert '未填零' in text and '绝对概率' in text


@pytest.mark.parametrize('rows', [
    [('female',0,'1'),('smoking_status',2,'1')],
    [('age_years',65,'a'),('female',0.5,'1'),('smoking_status',2,'1')],
    [('age_years',65,'a'),('female',0,'1'),('smoking_status',1.5,'1')],
    [('age_years','nan','a'),('female',0,'1'),('smoking_status',2,'1')],
    [('age_years',65,'kg'),('female',0,'1'),('smoking_status',2,'1')],
    [('age_years',54,'a'),('female',0,'1'),('smoking_status',2,'1')],
    [('age_years',65,'a'),('female',0,'1'),('smoking_status',2,'1'),('BMI',30,'kg/m^2')],
    [('age_years',65,'a'),('female',0,'1'),('smoking_status',2,'1'),('age',70,'a')],
])
def test_invalid_current_data_clears_previous_output(tmp_path, rows):
    assert run(tmp_path) == 0
    assert run(tmp_path, current=rows) == 3
    assert (tmp_path/'out/problems.json').exists()
    assert not (tmp_path/'out/levers.json').exists()
    result = json.loads((tmp_path/'out/result.json').read_text())
    assert all(x['value'] is None for x in result['outputs'].values())


def test_hrs_requires_bmi_and_education_in_both_profiles(tmp_path):
    common = [('age_years',65,'a'),('female',0,'1'),('smoking_status',0,'1')]
    assert run(tmp_path, model='hrs-white', reference=common) == 3
    problems = json.loads((tmp_path/'out/problems.json').read_text())['problems']
    assert {p['key'] for p in problems} == {'bmi_kg_m2','education'}


def test_hrs_smoking_target_reproduces_s12_and_continuous_sensitivity(tmp_path):
    rows = [('age_years',65,'a'),('female',0,'1'),('smoking_status',0,'1'),('bmi_kg_m2',30,'kg/m^2'),('education',1,'1')]
    assert run(tmp_path, model='hrs-white', current=rows, reference=rows,
               targets=[('smoking_status',1,'1'),('BMI',29,'kg/m^2')]) == 0
    levers = json.loads((tmp_path/'out/levers.json').read_text())
    smoking = next(x for x in levers['levers'] if x['key']=='smoking_status')
    # S12 White Former/current 0.530, directly printed.
    assert smoking['relative_odds_ratio'] == pytest.approx(0.530)
    # Combined inputs are synthetic: verify algebraic composition, not paper validation.
    bmi = next(x for x in levers['levers'] if x['key']=='bmi_kg_m2')
    assert levers['targets']['relative_odds_ratio'] == pytest.approx(smoking['relative_odds_ratio'] * bmi['relative_odds_ratio'])
    derivative = next(x for x in levers['sensitivity'] if x['key']=='bmi_kg_m2')['or_derivative_per_unit']
    current = dict(age_years=65,female=0,smoking_status=0,bmi_kg_m2=30,education=1)
    bumped = {**current,'bmi_kg_m2':30.0001}
    assert derivative == pytest.approx((report.relative_odds('hrs-white',bumped,current)-report.relative_odds('hrs-white',current,current))/0.0001, rel=1e-5)


def test_gateway_former_does_not_erase_smoking_history(tmp_path):
    rows = [('age_years',65,'a'),('female',0,'1'),('smoking_status',0,'1')]
    assert run(tmp_path,current=rows,targets=[('smoking_status',1,'1')]) == 0
    lever = json.loads((tmp_path/'out/levers.json').read_text())
    assert lever['targets']['relative_odds_ratio'] == pytest.approx(lever['current']['relative_odds_ratio'])
    assert run(tmp_path,current=rows,targets=[('smoking_status',2,'1')]) == 3


@pytest.mark.parametrize('targets', [[('age_years',60,'a')],[('female',1,'1')],[('medication',0,'1')],[]])
def test_unsupported_targets_rejected(tmp_path, targets):
    assert run(tmp_path, targets=targets) == 3


def test_missing_files_wrong_model_and_diagnosis(tmp_path):
    assert report.main(['--out',str(tmp_path/'out')]) == 3
    assert run(tmp_path, extra=['--reference',str(tmp_path/'absent.csv')]) == 3
    assert run(tmp_path, extra=['--model','unknown']) == 3
    assert run(tmp_path, extra=['--diabetes','0']) == 3


def test_profile_flags_and_header_aliases(tmp_path):
    ref = csv_file(tmp_path,'ref.csv',[('age_years',65,'a'),('female',0,'1'),('smoking_status',2,'1')])
    current = tmp_path/'current.csv'
    current.write_text('item,value,unit\nsmoking_status,2,1\n')
    assert report.main(['--measurements',str(current),'--reference',str(ref),
        '--model','gateway-charls','--diabetes','1','--age','65','--sex','女','--out',str(tmp_path/'out')]) == 0
    result = json.loads((tmp_path/'out/result.json').read_text())
    assert result['outputs']['relative_odds_ratio']['value'] == pytest.approx(1.643)


@pytest.mark.parametrize('model', MODELS)
def test_all_model_reports_and_inverse_comparisons(tmp_path, model):
    assert run(tmp_path, model=model) == 0
    a = dict(age_years=65,female=0,smoking_status=2,bmi_kg_m2=30,education=1)
    b = dict(age_years=75,female=1,smoking_status=1,bmi_kg_m2=28,education=5)
    # Structural property, not a manufactured external expected result.
    assert report.relative_odds(model,a,b) == pytest.approx(1/report.relative_odds(model,b,a))


def test_other_printed_groups_and_education_references():
    ref = dict(age_years=65,female=0,smoking_status=2,bmi_kg_m2=30,education=1)
    # S11 KLoSA Age 1.053; S11 HAALSI Ever Smoked 2.569.
    assert report.relative_odds('gateway-klosa',{**ref,'age_years':66},ref) == pytest.approx(1.053)
    assert report.relative_odds('gateway-haalsi',{**ref,'smoking_status':1},ref) == pytest.approx(2.569)
    # S12 Black College+ 0.338; Hispanic Some College 0.390; Other College+ 0.939.
    assert report.relative_odds('hrs-black',{**ref,'education':5},ref) == pytest.approx(0.338)
    assert report.relative_odds('hrs-hispanic',{**ref,'education':4},ref) == pytest.approx(0.390)
    assert report.relative_odds('hrs-other',{**ref,'education':5},ref) == pytest.approx(0.939)
