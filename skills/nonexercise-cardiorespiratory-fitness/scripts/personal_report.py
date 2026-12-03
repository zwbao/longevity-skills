"""Printed NASA worksheet, with manifest input validation and target scenarios."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (ACTIVITY_DESCRIPTIONS, ACTIVITY_SCORES, BOUNDARY,
                     COEFFICIENTS, MET_TO_VO2, TARGET_NOTE, TITLE)


def calculate(values, age, sex):
    inputs = dict(values, age=age, sex=int(sex == 'male'))
    activity = ACTIVITY_SCORES[values['activity_level']]
    met = COEFFICIENTS['intercept'] + activity + sum(
        COEFFICIENTS[key] * inputs[key]
        for key in ('age', 'sex', 'bmi_kg_m2', 'resting_hr_per_min'))
    return {'estimated_crf_met': met, 'estimated_vo2_ml_kg_min': met * MET_TO_VO2,
            'activity_score_met': activity}


def problem(key, kind, message, manifest):
    spec = next((s for s in manifest['inputs'] if s['key'] == key), {})
    return skillkit.Problem(key, spec.get('label_zh', key), kind, message)


def collect(path, manifest, partial=False):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError) as exc:
        return {}, [problem('measurements', 'file', f'无法读取输入表：{exc}', manifest)]
    issues = [p for p in data.problems if not (partial and p.kind == 'missing')]
    issues += [problem(k, 'unknown', f'无法识别项目：{k}；请使用清单中的名称。', manifest)
               for k in data.unmatched]
    level = data.values.get('activity_level')
    if level is not None and level not in ACTIVITY_SCORES:
        issues.append(problem('activity_level', 'category', '活动等级必须是图1的1至5整数，不能填小数或MET加分。', manifest))
    if partial and not data.values and not issues:
        issues.append(problem('targets', 'missing', '目标表至少需要一项BMI、静息心率或活动等级。', manifest))
    return data.values, issues


def difference(new, old):
    return {key: new[key] - old[key] for key in old}


def levers(values, age, sex, targets, manifest):
    current = calculate(values, age, sex)
    inputs = dict(values, age=age, sex=sex)
    sensitivity = []
    for spec in manifest['inputs']:
        key = spec['key']
        item = {'key': key, 'label_zh': spec['label_zh'], 'unit': spec.get('unit', ''),
                'value': inputs[key], 'modifiable': key not in ('age', 'sex')}
        if key == 'activity_level':
            item.update(method='discrete_category_contrasts', alternatives=[
                {'to': level, 'delta': difference(calculate(dict(values, activity_level=level), age, sex), current)}
                for level in ACTIVITY_SCORES if level != values[key]])
        elif key == 'sex':
            item.update(method='fixed_profile_contrast', contrast='female_to_male',
                        delta={'estimated_crf_met': COEFFICIENTS[key],
                               'estimated_vo2_ml_kg_min': COEFFICIENTS[key]*MET_TO_VO2,
                               'activity_score_met': 0}, note_zh='固定编码差异，不是可改变目标。')
        else:
            item.update(method='analytic_derivative', derivatives={
                'estimated_crf_met': COEFFICIENTS[key],
                'estimated_vo2_ml_kg_min': COEFFICIENTS[key]*MET_TO_VO2,
                'activity_score_met': 0})
        sensitivity.append(item)
    result = {'schema': 'longevity-levers/1', 'model': manifest['name'], 'model_zh': TITLE,
              'current': current, 'sensitivity': sensitivity, 'levers': [],
              'note_zh': TARGET_NOTE + BOUNDARY}
    for key, target in targets.items():
        moved = calculate(dict(values, **{key: target}), age, sex)
        spec = skillkit.spec_by_key(manifest, key)
        result['levers'].append({'key': key, 'label_zh': spec['label_zh'], 'unit': spec['unit'],
                                 'from': values[key], 'to': target, 'outputs': moved,
                                 'delta': difference(moved, current)})
    if targets:
        moved = calculate(dict(values, **targets), age, sex)
        result['targets'] = {'values': targets, 'outputs': moved, 'delta': difference(moved, current)}
    return result


def fail(out, issues):
    path = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    heading, rest = path.read_text(encoding='utf-8').split('\n', 1)
    path.write_text(heading + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + rest, encoding='utf-8')
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='20至70岁，可为小数年')
    parser.add_argument('--sex', help='male/男 或 female/女')
    parser.add_argument('--targets', type=Path, help='可选BMI、静息心率、活动等级目标，marker,value,unit')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'levers.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, issues = collect(args.measurements, manifest)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
    except ValueError:
        issues.append(problem('age', 'parse', '年龄需要有限的数值，单位为年。', manifest))
    issues.extend(skillkit.check_scalar(manifest, 'age', age))
    sex_text = (args.sex or '').strip().lower()
    sex = {'男': 'male', '女': 'female'}.get(sex_text, sex_text)
    if sex not in ('male', 'female'):
        issues.append(problem('sex', 'category', '请提供male（男）或female（女），不能猜测方程使用的性别系数。', manifest))
    targets = {}
    if args.targets is not None:
        targets, target_issues = collect(args.targets, manifest, partial=True)
        issues.extend(target_issues)
    if issues:
        return fail(args.out, issues)
    outputs = calculate(values, age, sex)
    scenarios = levers(values, age, sex, targets, manifest)
    examined = [outputs] + [item['outputs'] for item in scenarios['levers']]
    if targets:
        examined.append(scenarios['targets']['outputs'])
    if any(item['estimated_crf_met'] <= 0 for item in examined):
        return fail(args.out, [problem('measurements', 'model_domain',
                    '当前输入或目标组合产生非正心肺适能估计，超出此回归式可解释范围；请核对原始测量，不通过改写数值凑出结果。', manifest)])
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f"估计心肺适能：**{outputs['estimated_crf_met']:.2f} MET**。",
             f"等价的估计最大摄氧量：{outputs['estimated_vo2_ml_kg_min']:.2f} ml/kg/min。",
             '这是同一回归估计的两种单位表达，不是两项独立测量。', '',
             f"输入：年龄{age:g}岁，方程性别{'男' if sex == 'male' else '女'}，BMI {values['bmi_kg_m2']:g} kg/m²，"
             f"静息心率{values['resting_hr_per_min']:g}次/分，活动等级{values['activity_level']:g}。",
             f"活动等级描述：{ACTIVITY_DESCRIPTIONS[values['activity_level']]}",
             f"活动项加分：{outputs['activity_score_met']:.2f} MET；这是方程项，不是活动本身消耗的MET。", '',
             '## 如何理解', '',
             '验证状态为暂定：原文完整算例与印出的系数不一致；本报告忠实使用NASA表5和图1的系数。',
             '研究使用20至70岁成人资料。NASA样本主要为受过高等教育的美国非西班牙裔白人职工，未使用影响心率的药物，运动心电图无异常；对其他人群不能保证同样准确。',
             '原研究在平卧或半卧休息5分钟后测心电图心率；手环全天平均、运动后心率不是同一种输入。',
             '研究为横断面分析，没有验证随时间或干预发生的真实适能变化。这里不按图1所列临床背景说明给个人分风险档，也不把队列误差当作你的置信区间。']
    if targets:
        lines += ['', '## 你提供的目标情景', '', TARGET_NOTE,
                  f"所有目标同时代入：{scenarios['targets']['outputs']['estimated_crf_met']:.2f} MET，"
                  f"相对当前模型估计变化{scenarios['targets']['delta']['estimated_crf_met']:+.2f} MET。"]
        for item in scenarios['levers']:
            lines.append(f"仅将{item['label_zh']}从{item['from']:g}改为{item['to']:g} {item['unit']}："
                         f"{item['outputs']['estimated_crf_met']:.2f} MET，变化{item['delta']['estimated_crf_met']:+.2f} MET。")
    lines += ['', f'边界：{BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
