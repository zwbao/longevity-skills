"""Summarize one complete SmartMe&You session; no diagnostic inference."""
import argparse
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ACCURACY_KEYS, RT_KEYS, TASK_COUNT, PDCD_AGE_RANGE, BOUNDARY


def calculate(values):
    return {
        'global_accuracy_pct': math.fsum(values[k] for k in ACCURACY_KEYS) / TASK_COUNT,
        'global_reaction_time_ms': math.fsum(values[k] for k in RT_KEYS) / TASK_COUNT,
    }


def problem(key, message, kind='value'):
    return skillkit.Problem(key, key, kind, message)


def main(argv=None):
    parser = argparse.ArgumentParser(description='SmartMe&You七项游戏总体表现')
    parser.add_argument('--measurements', type=Path, help='同一轮十四项记录，marker,value,unit CSV')
    parser.add_argument('--age', help='可选，年龄（岁），不进入计算')
    parser.add_argument('--sex', help='可选，male/female或男/女，不进入计算')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'report.md', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = {}, []
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values = collected.values
        problems.extend(collected.problems)
        problems.extend(problem(name, f'无法识别项目「{name}」，请按任务编号填写。', 'unknown')
                        for name in collected.unmatched)
    except (OSError, ValueError, UnicodeError) as exc:
        problems.append(problem('measurements', f'无法读取测量表：{exc}', 'file'))
    for key in RT_KEYS:
        if key in values and values[key] <= 0:
            problems.append(problem(key, '反应时必须大于0；未测到有效反应时不能填0。'))
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, 'age', age))
        except ValueError:
            problems.append(problem('age', '年龄须为有限数值，单位为岁。', 'parse'))
    if args.sex is not None and args.sex.strip().lower() not in ('male', 'female', '男', '女'):
        problems.append(problem('sex', '性别请填male/female或男/女，或省略；不参与计算。'))
    title = 'SmartMe&You游戏表现报告'
    header = [f'# {title}', '', *paper_card_lines(), '']
    if problems:
        skillkit.write_problems(args.out, problems, title, BOUNDARY)
        body = skillkit.problems_markdown(problems, title, BOUNDARY).split('\n', 2)[2]
        (args.out / 'report.md').write_text('\n'.join(header) + '\n' + body, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    skillkit.write_result(args.out, manifest, result)
    lines = header + [
        '## 你的结果', '',
        f"总体正确率：{result['global_accuracy_pct']:.2f}%。",
        f"总体反应时：{result['global_reaction_time_ms']:.2f}毫秒。", '',
        '两项结果各自是七项任务的算术平均，每项权重相同；不按试次数加权，也不把正确率与反应时合成一个分数。',
        '正确率较高表示本轮答对比例较高，反应时较短表示反应较快；两项需同时看，不能据此划分正常或异常。', '',
        '| 任务编号 | 正确率（%） | 反应时（毫秒） |', '|---|---:|---:|',
    ]
    for i, (a, r) in enumerate(zip(ACCURACY_KEYS, RT_KEYS), 1):
        lines.append(f'| {i} | {values[a]:.2f} | {values[r]:.2f} |')
    lines += ['', '## 如何理解', '',
              '输入应来自原平台同一轮完整测试，不能拼接不同日期、不同设置或其他游戏的结果。'
              '本工具不实施游戏，也不从点击记录重建逐任务正确率或反应时。',
              '研究比较了认知未受损老年人与帕金森病相关认知受损者，主要分析首次院内测试，'
              '补充材料另分析首次居家测试子组；尚未验证长期变化的临床阈值。'
              '视觉、手部运动、设备操作熟悉程度和测试环境也会影响表现。',
              '数值核对使用论文逐任务组均值与总体组均值，不代表复现了某位受试者的原始测试。']
    if age is None:
        lines.append('未提供年龄，未核对年龄适用性；论文PDCD组纳入年龄为55–90岁。')
    elif not PDCD_AGE_RANGE[0] <= age <= PDCD_AGE_RANGE[1]:
        lines.append(f'你的年龄为{age:g}岁，超出论文PDCD组55–90岁纳入范围；算术汇总仍可进行，临床适用性未验证。')
    lines += ['', f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
