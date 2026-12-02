"""NASA non-exercise CRF worksheet, frozen printed coefficients; standard library."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (ACTIVITY_SCORES, ACTIVITY_TEXT, BOUNDARY, COEFFICIENTS,
                     MET_TO_VO2, SCENARIO_NOTE)


def evaluate(age, sex, values):
    c = COEFFICIENTS
    activity = ACTIVITY_SCORES[values['activity_level']]
    mets = (c['intercept'] + c['sex'] * (sex == 'male') + c['age'] * age
            + c['bmi_kg_m2'] * values['bmi_kg_m2']
            + c['resting_hr_bpm'] * values['resting_hr_bpm'] + activity)
    return {'estimated_crf_mets': mets, 'estimated_vo2_ml_kg_min': mets * MET_TO_VO2,
            'activity_score_mets': activity}


def levers(age, sex, values, targets):
    current = evaluate(age, sex, values)
    sensitivity = []
    for key, value, unit in [('age', age, 'a'), ('sex', int(sex == 'male'), '1'),
                             ('bmi_kg_m2', values['bmi_kg_m2'], 'kg/m^2'),
                             ('resting_hr_bpm', values['resting_hr_bpm'], '/min')]:
        sensitivity.append({'key': key, 'value': value, 'unit': unit,
                            'kind': 'binary' if key == 'sex' else 'continuous',
                            'mets_per_unit': COEFFICIENTS[key],
                            'modifiable': key not in ('age', 'sex')})
    sensitivity.append({'key': 'activity_level', 'value': values['activity_level'],
                        'unit': '1', 'kind': 'categorical', 'modifiable': True,
                        'alternatives': [
                            {'level': level, 'mets_delta': score - current['activity_score_mets']}
                            for level, score in ACTIVITY_SCORES.items()]})
    out = {'schema': 'longevity-levers/1', 'model': 'nasa-nonexercise-crf',
           'model_zh': 'NASA非运动心肺适能公式（暂定）', 'current': current,
           'sensitivity': sensitivity, 'levers': [], 'note_zh': SCENARIO_NOTE}
    for key, target in targets.items():
        moved = evaluate(age, sex, dict(values, **{key: target}))
        out['levers'].append({'key': key, 'from': values[key], 'to': target,
                              'outputs': moved,
                              'estimated_crf_mets_delta': moved['estimated_crf_mets'] - current['estimated_crf_mets']})
    if targets:
        moved = evaluate(age, sex, dict(values, **targets))
        out['targets'] = {'values': targets, **moved,
                          'estimated_crf_mets_delta': moved['estimated_crf_mets'] - current['estimated_crf_mets']}
    return out


def collect(path, manifest, target=False):
    spec = copy.deepcopy(manifest)
    if target:
        for item in spec['inputs']:
            item['required'] = False
    try:
        collected = skillkit.collect_file(path, spec)
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        collected = skillkit.Collected()
        collected.problems.append(skillkit.Problem('targets' if target else 'measurements',
            '目标表' if target else '测量表', 'file', f'无法读取表格：{exc}'))
        return collected
    level = collected.values.get('activity_level')
    if level is not None and not level.is_integer():
        collected.problems.append(skillkit.Problem('activity_level', '活动等级', 'category',
                                                  '活动等级须为图1的1–5整数，不能填加分值。'))
    if target:
        for name in collected.unmatched:
            collected.problems.append(skillkit.Problem(name, name, 'target',
                                                      f'目标表中的{name}不受支持；仅接受BMI、静息心率和活动等级。'))
        if not collected.values and not collected.problems:
            collected.problems.append(skillkit.Problem('targets', '目标表', 'missing', '目标表至少要有一个有效目标。'))
    return collected


def main():
    parser = argparse.ArgumentParser(description='按NASA原始系数估算心肺适能（示例复现尚未通过）。')
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json', 'levers.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    collected = collect(args.measurements, manifest)
    problems = list(collected.problems)
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, 'age', age))
    except (ValueError, TypeError):
        age = None
        problems.append(skillkit.Problem('age', '实足年龄', 'parse', '年龄须为20–70岁之间的有限数值。'))
    sex = {'male': 'male', 'm': 'male', '男': 'male', '1': 'male',
           'female': 'female', 'f': 'female', '女': 'female', '0': 'female'}.get((args.sex or '').strip().lower())
    if sex is None:
        problems.append(skillkit.Problem('sex', '模型使用的性别', 'category', '缺少或无法识别性别；须为male/男/1或female/女/0。'))
    wanted = collect(args.targets, manifest, target=True) if args.targets is not None else skillkit.Collected()
    problems.extend(wanted.problems)
    header = ['# 非运动心肺适能估算', '', *paper_card_lines(), '']
    if problems:
        skillkit.write_problems(args.out, problems, '非运动心肺适能估算', BOUNDARY)
        (args.out / 'report.md').write_text('\n'.join(header + [
            '## 输入没有通过检查', '', '这次没有计算。',
            *['- ' + p.message_zh for p in problems], '', '边界：' + BOUNDARY, '']), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    values = collected.values
    outputs = evaluate(age, sex, values)
    scenarios = levers(age, sex, values, wanted.values)
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = header + [
        '## 你的结果', '',
        '**暂定结果：原始系数已核对，但尚未复现论文印刷的个人示例。**', '',
        f"估计心肺适能：**{outputs['estimated_crf_mets']:.2f} METs**。",
        f"对应最大摄氧量估计值：**{outputs['estimated_vo2_ml_kg_min']:.2f} ml/kg/min**。", '',
        f"输入：年龄{age:g}岁，{'男' if sex == 'male' else '女'}，BMI {values['bmi_kg_m2']:g} kg/m²，"
        f"静息心率{values['resting_hr_bpm']:g}次/分，活动等级{values['activity_level']:g}。",
        '活动描述：' + ACTIVITY_TEXT[values['activity_level']], '',
        '这是方程估计值，不是实测最大摄氧量，也不据此分为健康或疾病风险档。',
        '原研究静息心率在卧位休息5分钟后以心电图测量；日常设备值可能与该协议不同。',
        'NASA推导样本未使用影响心率的药物且运动心电图无异常；其他情形的适用性未在本技能核验。',
    ]
    if outputs['estimated_crf_mets'] <= 0:
        lines += ['当前输入组合使线性方程得到非正值，不具生理解释；保留原始计算值，不截断为正常值。']
    if collected.unmatched:
        lines += ['未进入公式的表格项目：' + '、'.join(collected.unmatched) + '。']
    if wanted.values:
        lines += ['', '## 目标情景', '', SCENARIO_NOTE,
                  f"全部目标代入后为{scenarios['targets']['estimated_crf_mets']:.2f} METs，"
                  f"相对当前公式值变化{scenarios['targets']['estimated_crf_mets_delta']:+.2f} METs。"]
        specs = {x['key']: x for x in manifest['inputs']}
        for item in scenarios['levers']:
            lines += [f"- 仅将{specs[item['key']]['label_zh']}由{item['from']:g}改为{item['to']:g}："
                      f"公式值变化{item['estimated_crf_mets_delta']:+.2f} METs。"]
    lines += ['', '边界：' + BOUNDARY, '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
