#!/usr/bin/env python3
"""Conditional fixed-effect contrasts from Supplementary Table S12, Model 8."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (TITLE, BOUNDARY, HR, SMOKING_HR, SMOKING_NAMES, ACTIVITY_MET,
                     ACTIVITY_CODES, EDUCATION_CODES, MODIFIABLE, SCENARIO_NOTE)


def activity_met_hours(values):
    return sum(values[key] * weight for key, weight in ACTIVITY_MET.items())


def contrast_from_differences(female, activity, bmi, alcohol, education, smoking, reference_smoking):
    """All differences are numerator minus denominator; random effects cancel."""
    delta = dict(female=female, ltpa_met_h_week=activity, bmi_kg_m2=bmi,
                 alcohol_g_day=alcohol, education_years=education)
    log_ratio = sum(math.log(HR[key]) * value for key, value in delta.items())
    log_ratio += math.log(SMOKING_HR[int(smoking)]) - math.log(SMOKING_HR[int(reference_smoking)])
    return math.exp(log_ratio)


def conditional_hr(current, reference):
    return contrast_from_differences(
        current['female'] - reference['female'],
        activity_met_hours(current) - activity_met_hours(reference),
        current['bmi_kg_m2'] - reference['bmi_kg_m2'],
        current['alcohol_g_day'] - reference['alcohol_g_day'],
        current['education_years'] - reference['education_years'],
        current['smoking_category'], reference['smoking_category'])


def problem(key, message, kind='value'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, label, partial=False):
    try:
        got = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem(label, f'{label}无法读取：{exc}', 'file')]
    problems = [p for p in got.problems if not (partial and p.kind == 'missing')]
    problems += [problem(name, f'{label}中无法识别的字段：{name}。', 'unknown') for name in got.unmatched]
    values = got.values
    for key in ACTIVITY_MET:
        if key in values:
            matched = next((code for code in ACTIVITY_CODES
                            if math.isclose(values[key], code, abs_tol=1e-10)), None)
            if matched is None:
                problems.append(problem(key, f'{label}的{key}需使用问卷编码时长：0、0.25、0.75、2.5、4小时。'))
            else:
                values[key] = matched
    if 'education_years' in values and values['education_years'] not in EDUCATION_CODES:
        problems.append(problem('education_years', f'{label}的教育年限需使用论文编码：{EDUCATION_CODES}。'))
    if 'smoking_category' in values and values['smoking_category'] not in range(6):
        problems.append(problem('smoking_category', f'{label}的吸烟分类只能为0至5的整数。'))
    # Include the source file role even for skillkit's unit/missing/range messages.
    for p in problems:
        if not p.message_zh.startswith(label): p.message_zh = f'{label}：{p.message_zh}'
    return values, problems


def read_sex(raw, key):
    if raw is None:
        return None, [problem(key, f'缺少{key}，需填male或female。', 'missing')]
    if raw not in ('male', 'female'):
        return None, [problem(key, f'{key}只能为male或female，对应论文的男性/女性分类。')]
    return int(raw == 'female'), []


def levers(current, reference, targets, manifest):
    base = conditional_hr(current, reference)
    specs = {s['key']: s for s in manifest['inputs']}
    sensitivity = []
    for key, value in current.items():
        item = {'key': key, 'value': value,
                'label_zh': specs.get(key, {}).get('label_zh', '女性相对男性'),
                'unit': specs.get(key, {}).get('unit', 'score')}
        if key in ACTIVITY_MET:
            beta = math.log(HR['ltpa_met_h_week']) * ACTIVITY_MET[key]
            item['conditional_hr_per_unit'] = base * beta
            item['note_zh'] = '数学局部导数；输入仍只接受问卷编码时长。'
        elif key in ('bmi_kg_m2', 'alcohol_g_day', 'education_years'):
            item['conditional_hr_per_unit'] = base * math.log(HR[key])
        else:
            choices = range(6) if key == 'smoking_category' else (0, 1)
            item['contrasts'] = [{'value': x, 'conditional_hr': conditional_hr(dict(current, **{key:x}), reference)}
                                 for x in choices]
            item['note_zh'] = '分类对照，不是类别编号的导数；并非所有类别都是可达到的目标。'
        sensitivity.append(item)
    result = {'schema': 'longevity-levers/1', 'model': 'ftc_s12_model8',
              'model_zh': TITLE, 'current': {'conditional_hr': base},
              'reference': reference, 'sensitivity': sensitivity, 'levers': [],
              'note_zh': SCENARIO_NOTE + BOUNDARY}
    for key, target in targets.items():
        changed = conditional_hr(dict(current, **{key:target}), reference)
        result['levers'].append({'key':key, 'label_zh':specs[key]['label_zh'],
            'unit':specs[key]['unit'], 'from':current[key], 'to':target,
            'conditional_hr':changed, 'conditional_hr_delta':changed-base,
            'target_vs_current_hr':changed/base})
    if targets:
        changed = conditional_hr(dict(current, **targets), reference)
        result['targets'] = {'values':targets, 'conditional_hr':changed,
                             'conditional_hr_delta':changed-base, 'target_vs_current_hr':changed/base}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--sex')
    parser.add_argument('--reference-sex')
    parser.add_argument('--age', help='Optional age context; does not enter the Cox contrast.')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json', 'levers.json', 'report.md'):
        (args.out/name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    current, problems = collect(args.measurements, manifest, '当前资料')
    reference, ref_problems = collect(args.reference, manifest, '参照资料')
    problems += ref_problems
    female, sex_problems = read_sex(args.sex, 'sex'); problems += sex_problems
    ref_female, sex_problems = read_sex(args.reference_sex, 'reference_sex'); problems += sex_problems
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, 'age', age)
        except ValueError:
            problems.append(problem('age', '年龄需为有限数字。'))
    targets = {}
    if args.targets:
        targets, target_problems = collect(args.targets, manifest, '目标资料', partial=True)
        problems += target_problems
        if not targets and not target_problems:
            problems.append(problem('targets', '目标资料为空，至少填写一个可改变的输入。'))
        for key in targets:
            if key not in MODIFIABLE:
                problems.append(problem(key, f'{key}不作为目标；不能改变教育经历或参照资料。'))
        if (targets.get('smoking_category') == 0 and current.get('smoking_category', 0) != 0):
            problems.append(problem('smoking_category', '有吸烟史不能把从未吸烟作为目标；既往吸烟编码为2。'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        content = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', content]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    current['female'] = female; reference['female'] = ref_female
    value = conditional_hr(current, reference)
    outputs = {'conditional_hr':value,
               'ltpa_met_h_week':activity_met_hours(current),
               'reference_ltpa_met_h_week':activity_met_hours(reference)}
    skillkit.write_result(args.out, manifest, outputs)
    scenarios = levers(current, reference, targets, manifest)
    (args.out/'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    lines = [f'# {TITLE}', '', *paper_card_lines(), '',
             f'你的条件相对危险比（当前资料 ÷ 参照资料）：**{value:.3f}**。',
             '参照由你提供，数值大于1表示模型中的条件瞬时死亡危险较高，小于1表示较低；不等于累计死亡概率。',
             '两组资料在相同年龄时间尺度、相同家庭随机效应条件下比较。没有估计你或参照者的家庭效应。', '',
             '| 输入 | 当前资料 | 参照资料 |', '|---|---:|---:|',
             f'| 性别 | {"女性" if female else "男性"} | {"女性" if ref_female else "男性"} |']
    for spec in skillkit.input_specs(manifest):
        key=spec['key']
        if key == 'smoking_category':
            a=SMOKING_NAMES[int(current[key])]; b=SMOKING_NAMES[int(reference[key])]
        else:
            a=f"{current[key]:g} {spec['unit']}"; b=f"{reference[key]:g} {spec['unit']}"
        lines.append(f"| {spec['label_zh']} | {a} | {b} |")
    lines += [f"| 折算活动量（MET-h/wk） | {outputs['ltpa_met_h_week']:g} | {outputs['reference_ltpa_met_h_week']:g} |", '',
        '活动时长是1990版问卷的编码值：无=0、不足半小时=0.25、半至1小时=0.75、2至3小时=2.5、4小时及以上=4；每项均为每周。',
        '使用单次问卷是长期资料的近似。原研究活动量取1975、1981、1990可用波次均值；现代资料、非芬兰人群和极端输入的适用性未验证。',
        '这是按论文四舍五入HR计算的固定效应之比。论文未提供基线生存函数或系数协方差，故不计算死亡概率、寿命或组合比值的置信区间。']
    if args.age is not None:
        lines.append(f'年龄记录：{args.age}岁；年龄是原模型的时间尺度，不作为一个额外系数，不能用此结果比较不同年龄的实际危险。')
    if targets:
        t=scenarios['targets']
        lines += ['', f"目标情景相对同一参照的条件危险比：{t['conditional_hr']:.3f}；目标情景 ÷ 当前情景：{t['target_vs_current_hr']:.3f}。", SCENARIO_NOTE]
    lines += ['', f'边界：{BOUNDARY}']
    (args.out/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
