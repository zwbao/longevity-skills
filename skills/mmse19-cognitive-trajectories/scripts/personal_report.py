"""Offline classification of three completed SABE abbreviated MMSE assessments."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, DEFICIT_MAX, SCORE_KEYS, SCORE_MAX,
                     STATE_LABELS, TRAJECTORY_LABELS, VISIT_LABELS)

TITLE = '19分简版MMSE认知轨迹'


def cognitive_state(score):
    return 'deficit' if score <= DEFICIT_MAX else 'no_deficit'


def classify_states(states):
    if len(states) != 3 or any(s not in STATE_LABELS for s in states):
        raise ValueError('需要三次完整的认知筛查状态；不接收死亡或失访编码。')
    if len(set(states)) == 1:
        return 'stable'
    if states[0] == states[2]:
        return 'fluctuating'
    return 'worsening' if states[0] == 'no_deficit' else 'improving'


def collect(path, manifest, scale, age, sex):
    try:
        collected = skillkit.collect_file(path, manifest)
        values, problems = dict(collected.values), list(collected.problems)
        for name in collected.unmatched:
            problems.append(skillkit.Problem(name, name, 'unknown',
                f'无法识别「{name}」；需标明第几次19分简版MMSE，不能使用未注明版本的MMSE。'))
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        values = {}
        problems = [skillkit.Problem('file', '测量文件', 'file', f'无法读取测量文件：{exc}')]
    for key, value in values.items():
        if not value.is_integer():
            problems.append(skillkit.Problem(key, key, 'value', '简版MMSE总分必须是整数。'))
    for key, raw in [('scale_max_score', scale), ('age', age)]:
        try:
            number = skillkit.parse_number(raw) if raw is not None else None
            problems += skillkit.check_scalar(manifest, key, number)
            if key == 'scale_max_score' and number is not None and number != SCORE_MAX:
                problems.append(skillkit.Problem(key, '量表版本', 'value',
                    '仅接受论文13条目、满分19的简版MMSE；请核对原始量表，其他版本不能换算。'))
        except ValueError:
            problems.append(skillkit.Problem(key, key, 'parse', '请填写有限数值。'))
    if sex is not None and sex not in ('male', 'female', '男', '女', '1', '0'):
        problems.append(skillkit.Problem('sex', '性别', 'value', '性别可省略，或填male/男/1、female/女/0。'))
    return values, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--scale-max', help='确认三次均为论文13条目、满分19的简版，填写19')
    parser.add_argument('--age', help='可选：首次测量年龄（岁），研究为60岁及以上')
    parser.add_argument('--sex', help='可选：仅作背景，不参与分类')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest, args.scale_max, args.age, args.sex)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        first, *rest = report.read_text(encoding='utf-8').splitlines()
        report.write_text('\n'.join([first, '', *paper_card_lines(), '', *rest]) + '\n', encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    states = tuple(cognitive_state(values[key]) for key in SCORE_KEYS)
    trajectory = classify_states(states)
    result = dict(zip(('first_state', 'second_state', 'third_state'), states))
    result['trajectory'] = trajectory
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f'轨迹类别：**{TRAJECTORY_LABELS[trajectory]}**。', '',
             '| 测量顺序 | 简版MMSE总分 | 筛查状态 |', '|---|---:|---|']
    for label, key, state in zip(VISIT_LABELS, SCORE_KEYS, states):
        lines.append(f'| {label} | {int(values[key])}/{SCORE_MAX} | {STATE_LABELS[state]} |')
    lines += ['', f'按时间从早到晚读取。总分≤{DEFICIT_MAX}达到论文认知缺损筛查阈值，'
              f'≥{DEFICIT_MAX + 1}未达到；分类看跨阈值变化，不看同一状态内分数升降。']
    if trajectory == 'stable':
        lines += ['“稳定”表示三次处于同一筛查状态；持续低于阈值也属于稳定，不代表认知正常。']
    elif trajectory == 'fluctuating':
        lines += ['两次跨阈值变化方向相反，最终回到首次筛查状态，因此归为波动。']
    elif trajectory == 'improving':
        lines += ['从达到筛查阈值变为未达到，并维持到第三次；这不等于疾病治愈或证明治疗有效。']
    else:
        lines += ['从未达到筛查阈值变为达到，并维持到第三次；这不等于确诊痴呆。']
    if args.age is not None:
        lines.append(f'首次测量年龄：{args.age}岁（不改变轨迹分类）。')
    if args.sex is not None:
        lines.append(f"性别：{'男' if args.sex in ('male', '男', '1') else '女'}（不改变轨迹分类）。")
    lines += ['', '适用范围：三次均完成同一种19分简版MMSE且测量时存活。死亡、失访、缺测不能填0分。'
              '论文把转入死亡也归为恶化，本报告仅描述完整认知测量的轨迹。',
              '研究来自巴西圣保罗60岁及以上社区居民，三次测量相隔约四年、五年。'
              '其他地区、语言版本或随访间隔的适用性未经该研究验证；本报告不推算未来状态。',
              '验证状态：暂定。已核对论文的分类规则；正文、表格和图中没有可独立复算的个人数值示例，不能声称已复现个人预测。',
              '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
