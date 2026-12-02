"""Offline classification and published fall-incidence association lookup."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, COGNITION_LABELS, COHORT_N,
                     COHORT_MEAN_FOLLOWUP_YEARS, COHORT_WHITE_PERCENT, CUTOFFS,
                     DISTANCE_M, GROUP_LABELS, INPUT_KEY, SEX_AGE_MAX,
                     SEX_LABELS, TITLE, classify, lookup_group)


def lookup(time_s, sex, cognition):
    speed = DISTANCE_M / time_s
    return {'walk_4m_time_s': time_s, 'gait_speed_m_s': speed,
            'slow_gait_cutoff_m_s': CUTOFFS[sex],
            **lookup_group(sex, classify(speed, sex, cognition))}


def collect(path, manifest, target=False):
    try:
        collected = skillkit.collect_file(path, manifest)
        problems = list(collected.problems)
        if collected.unmatched:
            problems.append(skillkit.Problem(INPUT_KEY, '四米步行时间', 'unknown',
                '无法识别项目：' + '、'.join(collected.unmatched)))
        values = collected.values
    except (OSError, ValueError, UnicodeError, AttributeError, TypeError) as exc:
        values = {}
        problems = [skillkit.Problem(INPUT_KEY, '四米步行时间', 'file', f'无法读取测量文件：{exc}')]
    if target:
        for problem in problems:
            problem.message_zh = '目标情景文件：' + problem.message_zh
    return values, problems


def levers(time_s, sex, cognition, target=None):
    current = lookup(time_s, sex, cognition)
    impaired = cognition in ('cind', 'dementia')
    slow = current['gait_cognition_group'] in ('slow_gait', 'both')
    other_group = ('impaired_cognition' if impaired else 'none') if slow else ('both' if impaired else 'slow_gait')
    other = lookup_group(sex, other_group)
    result = {
        'schema': 'longevity-levers/1', 'model': 'oldest-old-gait-cognition-fall-groups',
        'model_zh': '步速与认知的研究分组查表', 'current': current,
        'sensitivity': [{'key': INPUT_KEY, 'unit': 's', 'value': time_s,
                         'method': 'adjacent_printed_groups',
                         'boundary_time_s': DISTANCE_M / CUTOFFS[sex],
                         'other_group': other,
                         'group_irr_delta': round(other['group_irr'] - current['group_irr'], 10),
                         'note_zh': '保持认知诊断与性别不变，展示步速切点另一侧的人群关联。分档无连续导数，同档结果相同不代表真实风险相同。'}],
        'levers': [],
        'note_zh': '这是不同研究分组的关联值对照，不是加快步速后的获益预测；不提供训练目标，不改变认知诊断。',
    }
    if target is not None:
        other = lookup(target, sex, cognition)
        delta = round(other['group_irr'] - current['group_irr'], 10)
        result['targets'] = {'values': {INPUT_KEY: target}, 'outputs': other, 'group_irr_delta': delta}
        result['levers'] = [{'key': INPUT_KEY, 'label_zh': '四米步行时间', 'unit': 's',
                            'from': time_s, 'to': target, 'outputs': other, 'group_irr_delta': delta}]
    return result


def group_lines(result):
    lower, upper = result['ci_lower'], result['ci_upper']
    ci = '参照组未报告区间' if lower is None else f'{lower:.2f}–{upper:.2f}'
    lines = [f"分组：**{GROUP_LABELS[result['gait_cognition_group']]}**。", '',
             '| 对应人群的跌倒发生率比（IRR） | 人群估计的 95% 置信区间 |',
             '|---:|---|', f"| {result['group_irr']:.2f} | {ci} |"]
    if lower is None:
        lines += ['', '这是同一性别的参照组；IRR=1 是比较基准，不表示没有跌倒风险。']
    elif lower <= 1 <= upper:
        lines += ['', '区间包含 1，研究未显示该组与参照组有统计学显著差异；这不等于没有跌倒风险。']
    else:
        lines += ['', '区间高于 1，说明该研究分组与较高的跌倒发生率相关。']
    return lines


def render(result, age, cognition, target=None):
    sex = result['sex_stratum']
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的分组', '',
             f"年龄：{age:g} 岁；研究性别分层：{SEX_LABELS[sex]}；既有认知评估：{COGNITION_LABELS[cognition]}。", '',
             f"四米步行计时：{result[INPUT_KEY]:g} s；由距离除以时间得到步速：{result['gait_speed_m_s']:.4f} m/s。", '',
             f"本研究对{SEX_LABELS[sex]}的慢步速定义为低于 {CUTOFFS[sex]:g} m/s；恰好等于切点不属于慢步速。分组使用未四舍五入的计算值。", '',
             *group_lines(result), '',
             '对应值来自表 2 按性别分层、人口学调整列，比较对象为同一性别中既无慢步速也无认知损害者。', '',
             'IRR 描述随访中跌倒次数发生率的组间比值，不是至少跌倒一次的概率，也不是未来半年或一年的个人预测；置信区间不是个人预测区间。', '',
             f'该美国队列主分析纳入 {COHORT_N} 人，平均随访 {COHORT_MEAN_FOLLOWUP_YEARS:g} 年，白人占 {COHORT_WHITE_PERCENT:g}%。年龄仅用于适用范围检查，不据个人年龄或教育重新调整关联值。', '',
             '切点是队列内中位数，尚不是经过临床验证的跌倒阈值。回忆跌倒次数可能有偏差，剩余混杂与人群差异限制外推。', '',
             '此处采用主分析；不根据助行器或既往跌倒情况改套小样本亚组。不能完成四米步行者不适用此输入路径，不得填写零或虚构时间。']
    if age > SEX_AGE_MAX[sex]:
        lines += ['', f'你超过该性别样本最高年龄 {SEX_AGE_MAX[sex]:g} 岁；该分组对照的外推不确定性更大。']
    if target is not None:
        lines += ['', '## 你指定的计时情景', '',
                  f'情景四米计时：{target:g} s；性别与既有认知诊断保持不变。', '',
                  *group_lines(lookup(target, sex, cognition)), '',
                  '这是不同研究分组的关联值对照，不是加快步速后的获益预测；同组数值不变不代表个人风险不变。']
    lines += ['', f'边界: {BOUNDARY}']
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex', help='female 或 male，按论文性别分层')
    parser.add_argument('--cognition', help='normal / cind / dementia，使用既有专业评估结论')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'problems.json', 'levers.json'):
        (args.out/name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄必须是以岁计的有限数值。'))
    if args.sex not in SEX_LABELS:
        problems.append(skillkit.Problem('sex', '性别', 'missing' if args.sex is None else 'parse',
                                        '请提供研究性别分层 female 或 male，不能猜测。'))
    if args.cognition not in COGNITION_LABELS:
        problems.append(skillkit.Problem('cognition', '认知状态', 'missing' if args.cognition is None else 'parse',
            '请提供既有专业认知评估结论：normal（无认知损害）、cind（认知损害但无痴呆）或 dementia（痴呆）；不能用主观健忘或单项量表分数替代。'))
    target = None
    if args.targets is not None:
        target_values, errors = collect(args.targets, manifest, target=True)
        problems += errors
        target = target_values.get(INPUT_KEY)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = report.read_text(encoding='utf-8').split('\n', 1)[1]
        report.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        skillkit.write_result(args.out, manifest, {spec['key']: None for spec in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    time_s = values[INPUT_KEY]
    result = lookup(time_s, args.sex, args.cognition)
    skillkit.write_result(args.out, manifest, result)
    (args.out/'report.md').write_text(render(result, age, args.cognition, target), encoding='utf-8')
    (args.out/'levers.json').write_text(json.dumps(levers(time_s, args.sex, args.cognition, target),
        ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
