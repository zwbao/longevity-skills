"""CAIDE 2006 integer score and printed 20-year logistic risk equation."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE_CUTS, EDUCATION_CUTS, THRESHOLDS, POINTS,
                     COEFFICIENTS, SCORE_CUTOFFS, MODIFIABLE, BOUNDARY, LEVER_NOTE)

TITLE = 'CAIDE 中年痴呆风险评分'


def calculate(values, model=1):
    weights = POINTS[model]
    age, education = values['age'], values['education_years']
    result = {
        'model': f'model_{model}',
        'age_points': weights['age'][0 if age < AGE_CUTS[0] else 1 if age <= AGE_CUTS[1] else 2],
        'education_points': weights['education'][0 if education < EDUCATION_CUTS[0] else 1 if education < EDUCATION_CUTS[1] else 2],
        'sex_points': weights['sex'] * values['sex'],
        'sbp_points': weights['sbp'] * (values['sbp_mmhg'] > THRESHOLDS['sbp_mmhg']),
        'bmi_points': weights['bmi'] * (values['bmi_kg_m2'] > THRESHOLDS['bmi_kg_m2']),
        'cholesterol_points': weights['cholesterol'] * (values['tc_mmol_l'] > THRESHOLDS['tc_mmol_l']),
        'activity_points': weights['inactivity'] * (1 - values['active']),
        'apoe_points': weights['apoe'] * values['apoe_e4'] if model == 2 else None,
    }
    total = sum(v for k,v in result.items() if k.endswith('_points') and v is not None)
    beta0, beta1, beta2 = COEFFICIENTS[model]
    result['caide_score'] = int(total)
    result['dementia_20y_pct'] = 100 / (1 + math.exp(-(beta0 + beta1 + beta2 * total)))
    result['screening_category'] = '达到论文筛查积分线' if total >= SCORE_CUTOFFS[model] else '未达到论文筛查积分线'
    return result


def problem(key, message, kind='value'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, *, targets=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError, TypeError, AttributeError) as exc:
        return {}, [problem('targets' if targets else 'measurements', f'无法读取输入表：{exc}', 'file')]
    values = dict(collected.values)
    problems = [p for p in collected.problems if not (targets and p.kind == 'missing')]
    for key in ('education_years', 'active', 'apoe_e4'):
        if key in values and not float(values[key]).is_integer():
            problems.append(problem(key, f'{key} 必须填整数；活动及APOE状态只接受0或1。'))
    if targets:
        problems.extend(problem(k, f'目标项 {k} 无法识别或不可改变；只支持收缩压、BMI、总胆固醇、活动状态。')
                        for k in collected.unmatched)
        problems.extend(problem(k, f'{k} 不属于可改变的目标项。') for k in values if k not in MODIFIABLE)
        if not values and not problems:
            problems.append(problem('targets', '目标文件没有可计算的目标。'))
    return values, problems


def levers(values, targets, model, manifest):
    current = calculate(values, model)
    specs = {s['key']:s for s in manifest['inputs']}
    payload = {'schema':'longevity-levers/1', 'model':f'caide_model_{model}',
               'model_zh':f'CAIDE 模型{model}', 'current':current,
               'sensitivity':[], 'levers':[], 'note_zh':LEVER_NOTE}
    # Discrete scores have no useful smooth derivative. Expose category
    # thresholds, with no prescribed target and no invented infinitesimal effect.
    for key in MODIFIABLE:
        payload['sensitivity'].append({
            'key':key, 'label_zh':specs[key]['label_zh'], 'unit':specs[key]['unit'],
            'value':values[key], 'kind':'categorical',
            'threshold':THRESHOLDS.get(key),
            'note_zh':'0=不活跃，1=活跃' if key == 'active' else '严格大于分界值才加分；等于分界值不加分。',
        })
    for key, target in targets.items():
        changed = calculate(dict(values, **{key:target}), model)
        payload['levers'].append({
            'key':key, 'label_zh':specs[key]['label_zh'], 'unit':specs[key]['unit'],
            'from':values[key], 'to':target, 'caide_score':changed['caide_score'],
            'score_delta':changed['caide_score']-current['caide_score'],
            'dementia_20y_pct':changed['dementia_20y_pct'],
            'risk_delta_pp':changed['dementia_20y_pct']-current['dementia_20y_pct'],
        })
    if targets:
        together = calculate(dict(values, **targets), model)
        payload['targets'] = {'values':targets, **together,
                              'risk_delta_pp':together['dementia_20y_pct']-current['dementia_20y_pct'],
                              'score_delta':together['caide_score']-current['caide_score']}
    return payload


def with_card(text):
    title, rest = text.split('\n', 1)
    return '\n'.join([title, '', *paper_card_lines(), '', rest.lstrip('\n')])


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--model', default='1', help='1: 基础版；2: 含APOE ε4版')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json','problems.json','levers.json','report.md'):
        (args.out/name).unlink(missing_ok=True)
    values, problems = collect(args.measurements, manifest)
    model = int(args.model) if args.model in ('1','2') else 1
    if args.model not in ('1','2'):
        problems.append(problem('model','模型只接受1或2。'))
    try:
        age = float(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
        if age is not None:
            values['age'] = age
            if not age.is_integer():
                problems.append(problem('age','请填写测量时已满的整数周岁，不自动舍入年龄。'))
    except ValueError:
        problems.append(problem('age','年龄必须是测量时的整数周岁。'))
    sexes = {'female':0, 'f':0, '女':0, 'male':1, 'm':1, '男':1}
    sex = sexes.get((args.sex or '').strip().lower())
    if sex is None:
        problems.append(problem('sex','请提供论文所用性别分类：female/女或male/男。', 'missing' if args.sex is None else 'value'))
    else:
        values['sex'] = sex
    if model == 2 and 'apoe_e4' not in values and not any(p.key=='apoe_e4' for p in problems):
        problems.append(problem('apoe_e4','含APOE版需提供已知ε4携带状态：0=非携带者，1=携带者；未知不能填0。','missing'))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, targets=True)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(with_card(path.read_text(encoding='utf-8')), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values, model)
    lever = levers(values, targets, model, manifest)
    rows = [f'# {TITLE}', '', *paper_card_lines(), '', '## 个人结果', '',
            f'所用版本：模型{model}（' + ('基础版' if model==1 else '含APOE ε4版') + '）。',
            f"CAIDE 积分：{result['caide_score']} 分。", 
            f"20年痴呆模型估计概率：{result['dementia_20y_pct']:.2f}%。",
            f"{result['screening_category']}（模型{model}为≥{SCORE_CUTOFFS[model]}分），不代表诊断。", '',
            '概率按积分连续方程计算；不是表3各积分组的观察发生率。研究的幸存者选择和人群差异会影响实际校准。', '',
            '| 输入 | 本次值 | 分项积分 |', '|---|---:|---:|']
    point_keys = {'age':'age_points','sex':'sex_points','education_years':'education_points',
                  'sbp_mmhg':'sbp_points','bmi_kg_m2':'bmi_points','tc_mmol_l':'cholesterol_points',
                  'active':'activity_points','apoe_e4':'apoe_points'}
    for spec in manifest['inputs']:
        key = spec['key']
        if key == 'apoe_e4' and model == 1:
            continue
        if key == 'sex':
            value = '男' if values[key] else '女'
        elif key == 'active':
            value = '活跃（1）' if values[key] else '不活跃（0）'
        elif key == 'apoe_e4':
            value = 'ε4携带者（1）' if values[key] else '非ε4携带者（0）'
        else:
            unit = '岁' if key == 'age' else '年' if key == 'education_years' else spec.get('unit', '')
            value = f"{values[key]:g} {unit}"
        rows.append(f"| {spec['label_zh']} | {value} | {result[point_keys[key]]:g} |")
    rows += ['', '活动状态1表示每周至少两次闲暇活动，每次至少20–30分钟且出汗、气喘；0表示未达到该定义。']
    if model==1 and 'apoe_e4' in values:
        rows += ['基础版未使用所提供的APOE信息；如要使用，请明确选择模型2。']
    if targets:
        together = lever['targets']
        rows += ['', '## 目标情景', '', LEVER_NOTE,
                 f"同时代入目标后：{together['caide_score']}分，模型概率{together['dementia_20y_pct']:.2f}%，"
                 f"与当前相差{together['risk_delta_pp']:+.2f}个百分点。"]
        rows.append('')
        for item in lever['levers']:
            unit = '' if item['unit'] == '1' else item['unit']
            rows.append(f"- 仅将{item['label_zh']}从{item['from']:g}改为{item['to']:g} {unit}："
                        f"积分变化{item['score_delta']:+g}，模型概率变化{item['risk_delta_pp']:+.2f}个百分点。")
    rows += ['', f'边界: {BOUNDARY}']
    (args.out/'report.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    (args.out/'levers.json').write_text(json.dumps(lever, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
