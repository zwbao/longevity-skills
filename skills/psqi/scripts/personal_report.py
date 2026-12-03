"""Offline PSQI scoring of a complete, already answered monthly questionnaire."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, COMPONENT_LABELS, DURATION_LOWER_H, EFFICIENCY_LOWER_PERCENT,
                     HOURS_PER_DAY, LATENCY_UPPER_MIN, ORDINAL_KEYS, PERCENT_FACTOR,
                     POOR_SLEEP_ABOVE, SUM_UPPER, TOTAL_MAX, VERSION_NOTE)

TITLE = 'PSQI 匹兹堡睡眠质量指数'


def latency_points(minutes):
    return sum(minutes > bound for bound in LATENCY_UPPER_MIN)


def duration_points(hours):
    return sum(hours < bound for bound in DURATION_LOWER_H)


def efficiency_points(percent):
    return sum(percent < bound for bound in EFFICIENCY_LOWER_PERCENT)


def sum_points(raw, kind):
    return next(score for score, upper in enumerate(SUM_UPPER[kind]) if raw <= upper)


def category(total):
    return '超过筛查界值，提示睡眠质量较差' if total > POOR_SLEEP_ABOVE else '未超过筛查界值'


def calculate(values):
    tib = (values['q3_getup_h'] - values['q1_bedtime_h']) % HOURS_PER_DAY
    efficiency = values['q4_sleep_h'] / tib * PERCENT_FACTOR
    other = int(values['q5j_frequency_score']) if values['q5j_comment_present'] else 0
    disturbances = sum(values[f'q5{x}_frequency_score'] for x in 'bcdefghi') + other
    components = {
        'subjective_quality_score': int(values['q6_quality_score']),
        'sleep_latency_score': sum_points(latency_points(values['q2_latency_min']) + values['q5a_frequency_score'], 'paired'),
        'sleep_duration_score': duration_points(values['q4_sleep_h']),
        'sleep_efficiency_score': efficiency_points(efficiency),
        'sleep_disturbance_score': sum_points(disturbances, 'disturbance'),
        'medication_score': int(values['q7_medication_score']),
        'daytime_dysfunction_score': sum_points(values['q8_awake_score'] + values['q9_enthusiasm_score'], 'paired')}
    total = sum(components.values())
    return {**components, 'psqi_global_score': total, 'screening_category': category(total),
            'time_in_bed_h': tib, 'sleep_efficiency_percent': efficiency, 'q5j_effective_score': other}


def with_card(text):
    first, *rest = text.splitlines()
    return '\n'.join([first, '', *paper_card_lines(), '', *rest]) + '\n'


def collect(path, manifest, age, sex):
    try:
        collected = skillkit.collect_file(path, manifest)
        values, problems = dict(collected.values), list(collected.problems)
        for name in collected.unmatched:
            problems.append(skillkit.Problem(name, name, 'unknown', f'无法识别项目「{name}」，请核对问卷题号。'))
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        values = {}
        problems = [skillkit.Problem('file', '问卷文件', 'file', f'无法读取问卷表：{exc}')]
    for key in ORDINAL_KEYS:
        if key in values and not values[key].is_integer():
            problems.append(skillkit.Problem(key, key, 'value', f'{key} 必须填写整数选项编码；未知不能填0。'))
    for key in ('q1_bedtime_h', 'q3_getup_h'):
        if values.get(key) == HOURS_PER_DAY:
            problems.append(skillkit.Problem(key, key, 'value', '午夜请写0；时刻按24小时制小数小时填写，不能写24或HH.MM。'))
    if all(key in values for key in ('q1_bedtime_h', 'q3_getup_h', 'q4_sleep_h')):
        tib = (values['q3_getup_h'] - values['q1_bedtime_h']) % HOURS_PER_DAY
        if tib == 0:
            problems.append(skillkit.Problem('q3_getup_h', '起床时刻', 'inconsistent', '就寝和起床时刻相同，无法区分0小时或24小时在床；请核对。'))
        elif values['q4_sleep_h'] > tib:
            problems.append(skillkit.Problem('q4_sleep_h', '实际睡眠时长', 'inconsistent', '自报睡眠时长超过就寝至起床的在床时长，请核对同一时间窗的答案。'))
    if age is not None:
        try:
            problems += skillkit.check_scalar(manifest, 'age', skillkit.parse_number(age))
        except ValueError:
            problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄应填写有限数值（岁）。'))
    if sex is not None and sex not in ('male', 'female', '男', '女', '1', '0'):
        problems.append(skillkit.Problem('sex', '性别', 'value', '性别可省略，或填male/男/1、female/女/0。'))
    return values, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='可选，仅作背景，不参与评分')
    parser.add_argument('--sex', help='可选，仅作背景，不参与评分')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest, args.age, args.sex)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        report.write_text(with_card(report.read_text(encoding='utf-8')), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             '评估时间窗：过去一个月的通常睡眠情况。',
             f"总分：**{result['psqi_global_score']} / {TOTAL_MAX}**；**{result['screening_category']}**。",
             f'原文界值为总分大于{POOR_SLEEP_ABOVE}；等于界值不属于超过。', '',
             '| 分量 | 得分（0–3） |', '|---|---:|']
    lines += [f'| {label} | {result[key]} |' for key, label in COMPONENT_LABELS.items()]
    lines += ['', f"在床时长：{result['time_in_bed_h']:.2f}小时；自报习惯性睡眠效率：{result['sleep_efficiency_percent']:.2f}%。",
              '效率由自报睡眠时长除以在床时长得到，显示值经过四舍五入，评分使用未舍入值；它不是手环或多导睡眠监测的测量结果。',
              '', VERSION_NOTE]
    if not values['q5j_comment_present']:
        lines += [f"Q5j未附其他原因说明，按作者2005年规则计为{result['q5j_effective_score']}分；其频率编码仍须明确填写，未作缺项插补。"]
    if args.age is not None or args.sex is not None:
        lines += ['年龄和性别仅作背景，不改变分数。']
    lines += ['', '各分量分数越高，表示该方面自报困难越多；药物使用项只是问卷计分，减少药物使用不是由本分数推导出的健康目标。',
              '本研究对象为美国成人健康对照、抑郁患者和睡眠门诊患者；中文字段仅用于录入说明，不构成经验证的中文问卷。',
              '分数可以用于整理与医生沟通的睡眠问题；低分也不能排除具体睡眠疾病。', '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
