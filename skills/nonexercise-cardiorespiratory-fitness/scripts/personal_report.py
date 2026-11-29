#!/usr/bin/env python3
"""Non-exercise CRF from the three printed Jurca 2005 equations."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (MODELS, MET_TO_VO2, ACTIVITY_DESCRIPTIONS, TITLE,
                     BOUNDARY, VALIDATION_NOTE)


def estimate(values, model='nasa'):
    c = MODELS[model]
    level = values['activity_level']
    if level not in (1, 2, 3, 4, 5):
        raise ValueError('activity_level must be an integer 1–5')
    activity = c['activity'][int(level) - 1]
    met = c['intercept'] + activity + sum(c[k] * values[k] for k in
                                           ('sex', 'age', 'bmi_kg_m2', 'resting_hr_bpm'))
    return {'crf_met': met, 'vo2max_ml_kg_min': met * MET_TO_VO2,
            'activity_score_met': activity, 'model': model}


def levers(values, targets, model='nasa'):
    c = MODELS[model]
    manifest = skillkit.load_manifest(__file__)
    specs = {i['key']: i for i in manifest['inputs']}
    current = estimate(values, model)
    sensitivity = []
    for key in ('age', 'bmi_kg_m2', 'resting_hr_bpm'):
        sensitivity.append({'key': key, 'label_zh': specs[key]['label_zh'],
                            'unit': specs[key]['unit'], 'value': values[key],
                            'met_per_unit': c[key], 'modifiable': key != 'age'})
    sensitivity.append({'key': 'sex', 'label_zh': '模型性别编码', 'unit': '1',
                        'value': values['sex'], 'modifiable': False,
                        'male_minus_female_met': c['sex']})
    sensitivity.append({'key': 'activity_level', 'label_zh': '活动等级',
                        'unit': 'score', 'value': values['activity_level'],
                        'kind': 'discrete', 'modifiable': True,
                        'options': [{'level': n, 'activity_score_met': score,
                                     'crf_met_delta': score - current['activity_score_met']}
                                    for n, score in enumerate(c['activity'], start=1)]})
    result = {'schema': 'longevity-levers/1', 'model': model,
              'model_zh': TITLE + '（' + model.upper() + '）',
              'current': current, 'sensitivity': sensitivity, 'levers': [],
              'note_zh': BOUNDARY + VALIDATION_NOTE}
    for key, target in targets.items():
        single = estimate(dict(values, **{key: target}), model)
        result['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'],
                                 'unit': specs[key]['unit'], 'from': values[key], 'to': target,
                                 'crf_met': single['crf_met'],
                                 'crf_met_delta': single['crf_met'] - current['crf_met']})
    if targets:
        combined = estimate(dict(values, **targets), model)
        result['targets'] = {'values': targets, **combined,
                             'crf_met_delta': combined['crf_met'] - current['crf_met']}
    return result


def problem(key, message, kind='parse'):
    return skillkit.Problem(key, key, kind, message)


def read_measurements(path, manifest, problems, target=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        problems.append(problem('targets' if target else 'measurements',
                                f'无法读取输入表：{exc}', 'file'))
        return {}
    problems.extend(collected.problems)
    for name in collected.unmatched:
        problems.append(problem(name, f'未识别项目「{name}」。请使用本技能的输入名称。', 'unknown'))
    values = collected.values
    if 'activity_level' in values and values['activity_level'] not in (1, 2, 3, 4, 5):
        problems.append(problem('activity_level', '活动等级必须是1到5的整数，不能填活动分数或平均等级。'))
    if target and not values and not problems:
        problems.append(problem('targets', '目标表没有可用的目标值。', 'missing'))
    return values


def scalar(raw, key, manifest, problems):
    if raw is None:
        problems.extend(skillkit.check_scalar(manifest, key, None))
        return None
    if key == 'sex':
        raw = {'male': '1', 'female': '0', 'm': '1', 'f': '0',
               '男': '1', '女': '0'}.get(raw.strip().lower(), raw)
    try:
        value = skillkit.parse_number(raw)
    except (ValueError, OverflowError):
        problems.append(problem(key, f'{key} 不是有效的有限数值；性别可填male/female或1/0。'))
        return None
    problems.extend(skillkit.check_scalar(manifest, key, value))
    if key == 'sex' and value not in (0, 1):
        problems.append(problem(key, '论文性别编码只接受female/0或male/1。'))
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--model', default='nasa')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json', 'levers.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    problems = []
    values = read_measurements(args.measurements, manifest, problems)
    values['age'] = scalar(args.age, 'age', manifest, problems)
    values['sex'] = scalar(args.sex, 'sex', manifest, problems)
    if args.model not in MODELS:
        problems.append(problem('model', '模型请选择nasa、acls或adnfs。'))
    targets = {}
    if args.targets is not None:
        target_manifest = copy.deepcopy(manifest)
        target_manifest['inputs'] = skillkit.input_specs(target_manifest)
        for item in target_manifest['inputs']:
            item['required'] = False
        targets = read_measurements(args.targets, target_manifest, problems, target=True)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = report.read_text(encoding='utf-8').split('\n', 2)[2]
        report.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = estimate(values, args.model)
    scenario = levers(values, targets, args.model)
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    report = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
              VALIDATION_NOTE, '', f"模型：{args.model.upper()}；活动等级：{int(values['activity_level'])}。",
              ACTIVITY_DESCRIPTIONS[args.model][int(values['activity_level']) - 1], '',
              f"估计最大心肺适能：**{result['crf_met']:.2f} MET**。",
              f"等价最大摄氧量估计：{result['vo2max_ml_kg_min']:.2f} mL/kg/min。",
              '这是按输入计算的估计值，不能将小数位理解为测量精度。', '',
              '## 适用范围', '',
              '研究对象为20–70岁成人；静息心率应对应卧位休息5分钟后的测量。'
              '原NASA样本未使用影响心率的药物，且运动心电图无异常；其他族群、疾病或用药情境的适用性未在这里验证。'
              '活动等级应按所选模型的量表自报，不能在三个模型之间直接互换。']
    if result['crf_met'] <= 0 or ('targets' in scenario and scenario['targets']['crf_met'] <= 0):
        report += ['', '当前输入或目标组合产生非正的模型估计，提示公式在此组合不适用；保留原始计算值，不应当作生理能力解释。']
    if targets:
        report += ['', '## 你提供的目标情景', '',
                   f"若所有目标同时代入，模型为{scenario['targets']['crf_met']:.2f} MET，"
                   f"相对当前变化{scenario['targets']['crf_met_delta']:+.2f} MET。",
                   '这不是目标推荐，也不是训练或治疗效果预测。', '']
        for item in scenario['levers']:
            report.append(f"- 仅改变{item['label_zh']}：{item['from']:g} → {item['to']:g} {item['unit']}，"
                          f"模型变化{item['crf_met_delta']:+.2f} MET。")
    report += ['', f'边界：{BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(report), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
