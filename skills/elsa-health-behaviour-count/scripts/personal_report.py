"""Offline questionnaire count from the specified medRxiv preprint."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (ALCOHOL_DAYS_MIN, BINARY_NO, BINARY_YES, BOUNDARY,
                     INPUT_RANGES, LABELS, TARGET_NOTE, TOTAL_MAX)

TITLE = 'ELSA 三项健康行为计数'


def calculate(values):
    scores = {
        'smoking_score': int(values['current_smoker_indicator']),
        'frequent_alcohol_score': (BINARY_YES if values['alcohol_days_per_week'] >= ALCOHOL_DAYS_MIN
                                   else BINARY_NO),
        'inactivity_score': int(values['inactive_indicator']),
    }
    return {**scores, 'health_behaviour_count': sum(scores.values())}


def collect(path, manifest, partial=False):
    try:
        collected = skillkit.collect_file(path, manifest)
        values = dict(collected.values)
        problems = [p for p in collected.problems if not (partial and p.kind == 'missing')]
        problems += [skillkit.Problem(name, name, 'unknown', f'无法识别问卷项目「{name}」。')
                     for name in collected.unmatched]
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        return {}, [skillkit.Problem('file', '问卷文件', 'file', f'无法读取问卷表：{exc}')]
    for key, value in values.items():
        if not value.is_integer():
            problems.append(skillkit.Problem(key, key, 'value', '问卷指示值和每周天数必须填整数；未知不可填0。'))
    if partial and not values and not problems:
        problems.append(skillkit.Problem('targets', '目标文件', 'missing', '目标表至少需要一项有效目标。'))
    return values, problems


def levers(values, targets, manifest):
    current = calculate(values)['health_behaviour_count']
    specs = {s['key']: s for s in manifest['inputs']}
    sensitivity = []
    for key, (low, high) in INPUT_RANGES.items():
        alternatives = []
        for value in range(low, high + 1):
            score = calculate(values | {key: value})['health_behaviour_count']
            alternatives.append({'value': value, 'health_behaviour_count': score,
                                 'health_behaviour_count_delta': score - current})
        sensitivity.append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': specs[key]['unit'],
                            'value': values[key], 'alternatives': alternatives})
    output = {'schema': 'longevity-levers/1', 'model': 'elsa_health_behaviour_count',
              'model_zh': TITLE, 'current': {'health_behaviour_count': current},
              'sensitivity': sensitivity, 'levers': [], 'note_zh': TARGET_NOTE}
    for key, target in targets.items():
        score = calculate(values | {key: target})['health_behaviour_count']
        output['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': specs[key]['unit'],
                                 'from': values[key], 'to': target, 'health_behaviour_count': score,
                                 'health_behaviour_count_delta': score - current})
    if targets:
        together = calculate(values | targets)['health_behaviour_count']
        output['targets'] = {'values': targets, 'health_behaviour_count': together,
                             'health_behaviour_count_delta': together - current}
    return output


def with_card(text):
    first, *rest = text.splitlines()
    return '\n'.join([first, '', *paper_card_lines(), '', *rest]) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age', help='可省略，仅作背景')
    parser.add_argument('--sex', help='可省略，仅作背景')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'levers.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    if args.age is not None:
        try:
            problems += skillkit.check_scalar(manifest, 'age', skillkit.parse_number(args.age))
        except ValueError:
            problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄应为有限数值（岁）。'))
    if args.sex is not None and args.sex not in ('male', 'female', '男', '女', '1', '0'):
        problems.append(skillkit.Problem('sex', '性别', 'value', '性别可省略，或填male/男/1、female/女/0。'))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, partial=True)
        problems += [skillkit.Problem(p.key, p.label, p.kind, '目标表：' + p.message_zh) for p in target_problems]
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        report.write_text(with_card(report.read_text(encoding='utf-8')), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    comparison = levers(values, targets, manifest)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f"行为计数：**{result['health_behaviour_count']} / {TOTAL_MAX} 分**。",
             '表示你符合下列研究定义的项目数；不设置低、中、高风险档。', '',
             '| 项目 | 得分 | 计分依据 |', '|---|---:|---|',
             f"| 当前吸烟 | {result['smoking_score']} | 当前吸烟计1；既往吸烟但现在不吸烟不计入 |",
             f"| 频繁饮酒 | {result['frequent_alcohol_score']} | 每周饮酒{int(values['alcohol_days_per_week'])}天；至少{ALCOHOL_DAYS_MIN}天计1 |",
             f"| 缺乏中等或剧烈运动 | {result['inactivity_score']} | 两类运动均从不或很少进行计1 |", '',
             '饮酒项只记录频率，不衡量酒精克数、杯数或单次大量饮酒；未计分不表示饮酒安全。',
             '运动项沿用原文“从不或很少”的自报类别，未换算成分钟数、步数或每周达标次数。',
             '中文问题为说明性翻译；本研究未验证中文问卷。',
             '来源为英国ELSA中老年人观察队列；本次当前问卷不是原研究多波次历史资料的重建。',
             '预印本，未经同行评审；尚无可复现的个人输入—总分算例。']
    if args.age is not None:
        lines.append(f'年龄：{args.age}岁（仅作背景，不改变计分）。')
    if args.sex is not None:
        lines.append(f"性别：{'男' if args.sex in ('male', '男', '1') else '女'}（仅作背景，不改变计分）。")
    if targets:
        lines += ['', '## 你提供的目标情景', '',
                  f"所有目标同时达到时：{comparison['targets']['health_behaviour_count']} / {TOTAL_MAX} 分；"
                  f"相对当前变化：{comparison['targets']['health_behaviour_count_delta']:+d} 分。",
                  '', '| 单项目标 | 当前→目标 | 仅改变该项后的总分 | 分差 |', '|---|---|---:|---:|']
        for row in comparison['levers']:
            lines.append(f"| {row['label_zh']} | {row['from']:g}→{row['to']:g} | {row['health_behaviour_count']} | {row['health_behaviour_count_delta']:+d} |")
        lines += ['', TARGET_NOTE]
    lines += ['', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(comparison, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
