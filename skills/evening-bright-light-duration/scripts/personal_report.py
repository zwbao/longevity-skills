"""Offline exposure-duration contrasts; no individual baseline hazard is estimated."""
import argparse
import csv
import io
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (ASSOCIATIONS, BOUNDARY, INPUT_UNITS, KEY, LABELS,
                     LIGHT_THRESHOLD_LX, SCENARIO_NOTE, TITLE, WINDOW)


def contrast(delta_hours):
    """Cox exposure-only contrast exp(log(HR per hour) * duration difference).

    Reverse contrasts invert and reorder the printed interval endpoints.
    Zero is the identity contrast, not an estimated risk or baseline survival.
    """
    result = {}
    for outcome, (hr, low, high) in ASSOCIATIONS.items():
        bounds = sorted((low ** delta_hours, high ** delta_hours))
        result[outcome] = (hr ** delta_hours, *bounds)
    return result


def compute(hours):
    result = {'exposure_hours': hours}
    for outcome, triple in contrast(hours).items():
        for suffix, value in zip(('hr', 'ci_low', 'ci_high'), triple):
            result[f'{outcome}_{suffix}_vs_zero'] = value
    return result


def levers(hours, targets):
    current = compute(hours)
    slopes = {f'{outcome}_hr_per_hour': math.log(triple[0]) * current[f'{outcome}_hr_vs_zero']
              for outcome, triple in ASSOCIATIONS.items()}
    result = {'schema': 'longevity-levers/1', 'model': 'evening-bright-light-duration',
              'model_zh': TITLE, 'current': current,
              'sensitivity': [{'key': KEY, 'unit': 'h', 'value': hours, **slopes,
                               'note_zh': '局部导数仅描述模型关联；定义域两端取单侧解释。'}],
              'levers': [], 'note_zh': SCENARIO_NOTE}
    if targets:
        target = targets[KEY]
        entry = {'key': KEY, 'unit': 'h', 'from': hours, 'to': target,
                 **compute(target), 'contrast_to_current': contrast(target - hours)}
        result['levers'].append(entry)
        result['targets'] = {'values': targets, **compute(target),
                             'contrast_to_current': contrast(target - hours)}
    return result


def problem(key, message, kind='invalid'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest):
    try:
        if path is not None:
            raw = path.read_text(encoding='utf-8-sig')
            delimiter = '\t' if raw[:2048].count('\t') > raw[:2048].count(',') else ','
            if any(None in row for row in csv.DictReader(io.StringIO(raw), delimiter=delimiter)):
                return {}, [problem('file', '测量表存在多余单元格，请检查分隔符。')]
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError, csv.Error, TypeError, AttributeError) as exc:
        return {}, [problem('file', f'无法读取测量表：{exc}')]
    issues = list(collected.problems)
    issues.extend(problem('file', f'未识别项目「{name}」。需要晚间超过指定照度的日均时长，不能用平均照度代替。')
                  for name in collected.unmatched)
    return collected.values, issues


def fail(out, manifest, issues):
    path = skillkit.write_problems(out, issues, TITLE, BOUNDARY)
    heading, rest = path.read_text().split('\n', 1)
    path.write_text(heading + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + rest)
    skillkit.write_result(out, manifest, {x['key']: None for x in manifest['outputs']})
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age', help='可选，年龄（岁），只作上下文')
    parser.add_argument('--sex', help='可选，male/female/男/女，只作上下文')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('report.md', 'result.json', 'problems.json', 'levers.json'):
        (args.out / filename).unlink(missing_ok=True)
    values, issues = collect(args.measurements, manifest)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            issues.extend(skillkit.check_scalar(manifest, 'age', age))
        except (TypeError, ValueError):
            issues.append(problem('age', '年龄应为有限数值，单位为岁。'))
    if args.sex is not None and args.sex not in ('male', 'female', '男', '女'):
        issues.append(problem('sex', '性别上下文应为 male/female/男/女；不提供时不作推定。'))
    targets = {}
    if args.targets is not None:
        targets, target_issues = collect(args.targets, manifest)
        issues.extend(target_issues)
    if issues:
        return fail(args.out, manifest, issues)
    hours = values[KEY]
    result = compute(hours)
    scenario = levers(hours, targets)
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的暴露记录', '',
             f'在每天 {WINDOW} 的时段内，照度严格超过 {LIGHT_THRESHOLD_LX} lx 的日均时长为 {hours:g} 小时。',
             '输入应来自一周的个人腕部光照记录，已校准并剔除未佩戴时段。缺失时段不能填零；单次房间读数、屏幕亮度和整晚平均照度都不能替代这个时长。',
             '这里采用正文统计方法的时长窗口；论文平均照度分析另用 20:00–23:30，二者不可混用。']
    if age is not None:
        lines.append(f'年龄上下文：{age:g} 岁；不参与本次关联换算。')
    if args.sex is not None:
        lines.append(f'性别上下文：{args.sex}；不参与本次关联换算。')
    lines += ['', '## 暴露情景对应的模型关联', '',
              '比较对象是同一时段每天零小时超过该照度、其他协变量相同的情景。零小时只是本工具选定的比较基准，未被指定为安全目标。',
              '下表为人群模型的危险比（HR）及由原表区间换算的 95% 置信区间，不能当作你的发病概率或个人置信区间。', '',
              '| 结局 | 模型 HR | 95% 置信区间 |', '|---|---:|---:|']
    for outcome, (hr, low, high) in contrast(hours).items():
        lines.append(f'| {LABELS[outcome]} | {hr:.4f} | {low:.4f}–{high:.4f} |')
    lines += ['', '本照度条件下，AMD 的原始区间跨过无关联值，不能宣称各类眼病都存在明确关联。总体青光眼与 POAG 的结局有重叠，不能相加。',
              '这些系数来自英国人体观察性队列，各结局排除了已有对应眼病的人；不能用于既有眼病的进展预测。单周腕部照度不能完整代表长期眼部受光或光谱组成。',
              '未计算个人绝对发病率：原文及补充表没有提供该用途所需的基线生存函数。未实现闭角型青光眼：正文表 3 与补充表 S23 在此照度条件的数字不一致。']
    if hours == 0:
        lines += ['零小时与零小时的比较恒为 1；区间退化为 1 只表示同一情景比较，不是无眼病风险或无研究不确定性。']
    if targets:
        target = targets[KEY]
        lines += ['', '## 你指定的时长情景', '', f'目标情景：每日 {target:g} 小时。', SCENARIO_NOTE, '',
                  '| 结局 | 目标相对当前的模型 HR | 95% 置信区间 |', '|---|---:|---:|']
        for outcome, (hr, low, high) in contrast(target - hours).items():
            lines.append(f'| {LABELS[outcome]} | {hr:.4f} | {low:.4f}–{high:.4f} |')
    lines += ['', f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
