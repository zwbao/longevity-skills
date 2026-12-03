"""Combine five existing SomaScan clock ages using the published mean."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, CLOCKS, EPIC_AGE_RANGE, N_CLOCKS, TARGET_NOTE, TITLE


def calculate(values):
    # All five are mandatory: never use a mean over available clocks.
    return math.fsum(values[key] for key in CLOCKS) / N_CLOCKS


def collect(path, manifest, partial=False):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return {}, [skillkit.Problem('measurements', '输入表', 'file', f'无法读取输入表：{exc}')]
    problems = [p for p in collected.problems if not (partial and p.kind == 'missing')]
    problems += [skillkit.Problem(key, key, 'unknown', f'无法识别项目「{key}」；请核对指定的五种时钟。')
                 for key in collected.unmatched]
    if partial and not collected.values and not problems:
        problems.append(skillkit.Problem('targets', '目标表', 'missing', '目标表至少需要一项指定时钟的年龄。'))
    return collected.values, problems


def levers(values, targets, manifest):
    current = calculate(values)
    specs = {s['key']: s for s in manifest['inputs']}
    result = {
        'schema': 'longevity-levers/1', 'model': manifest['name'], 'model_zh': TITLE,
        'current': {'global_age_years': current},
        'sensitivity': [
            {'key': key, 'label_zh': specs[key]['label_zh'], 'unit': 'a', 'value': values[key],
             'years_per_unit': 1 / N_CLOCKS, 'modifiable': False,
             'note_zh': '这是已算好的时钟读数，非可直接处方改变的健康指标。'}
            for key in CLOCKS
        ],
        'levers': [], 'note_zh': TARGET_NOTE,
    }
    for key, target in targets.items():
        moved = calculate(dict(values, **{key: target}))
        result['levers'].append({
            'key': key, 'label_zh': specs[key]['label_zh'], 'unit': 'a',
            'from': values[key], 'to': target, 'global_age_years': moved,
            'global_age_delta': moved - current,
        })
    if targets:
        together = calculate(dict(values, **targets))
        result['targets'] = {'values': targets, 'global_age_years': together,
                             'global_age_delta': together - current}
    return result


def fail(out, problems):
    path = skillkit.write_problems(out, problems, TITLE, BOUNDARY)
    heading, rest = path.read_text(encoding='utf-8').split('\n', 1)
    path.write_text(heading + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + rest, encoding='utf-8')
    return skillkit.EXIT_INPUT_PROBLEM


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path, help='五项既有预测年龄：marker,value,unit')
    parser.add_argument('--age', help='可选，采血时实足年龄，单位年；仅用于人群适用范围提示')
    parser.add_argument('--sex', help='可选，male/男 或 female/女；仅作背景')
    parser.add_argument('--targets', type=Path, help='可选，同格式的假设时钟年龄；不表示干预效果')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('report.md', 'result.json', 'levers.json', 'problems.json'):
        (args.out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems.extend(skillkit.check_scalar(manifest, 'age', age))
        except ValueError:
            problems.append(skillkit.Problem('age', '实足年龄', 'parse', '采血年龄需要有限数值，单位为年。'))
    sex = None
    if args.sex is not None:
        sex = {'male': '男', 'female': '女', '男': '男', '女': '女'}.get(args.sex.strip().lower())
        if sex is None:
            problems.append(skillkit.Problem('sex', '性别', 'category', '性别背景仅接受 male/男 或 female/女；也可不提供。'))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, partial=True)
        problems.extend(target_problems)
    if problems:
        return fail(args.out, problems)

    result = calculate(values)
    scenarios = levers(values, targets, manifest)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f'Global 蛋白组预测年龄：**{result:.2f} 岁**。', '',
             '计算方式：Tanaka、Lehallier、Sathyan、Oh conventional、Wang midlife 五项预测年龄相加后除以五。', '',
             '验证状态：仍在验证。公式已核对，公开材料未提供可复现的个人五项输入及对应输出。', '',
             '| 输入时钟 | 预测年龄（岁） |', '|---|---:|']
    specs = {s['key']: s for s in manifest['inputs']}
    lines += [f"| {specs[key]['label_zh']} | {values[key]:g} |" for key in CLOCKS]
    lines += ['', '这些年龄必须来自同一人、同一次采血，并已完成各原始时钟要求的预处理；'
              'Oh 必须为 conventional 模型，Wang 必须为 midlife 模型。', '',
              '论文用于疾病关联分析的年龄差先逐时钟做 LOWESS 队列校正，再平均并标准化。'
              '这里的均值不是该年龄差，也不能通过减去实足年龄得到论文的校正结果。', '',
              '研究主要来自欧洲白人人群；原始时钟存在平台校准偏差和随年龄变化的预测误差，'
              '均值偏低不能解释为健康更好或已经逆龄。']
    if age is not None:
        lines += ['', f'采血时实足年龄：{age:g} 岁（背景，不参与均值）。']
        if not EPIC_AGE_RANGE[0] <= age <= EPIC_AGE_RANGE[1]:
            lines += ['采血年龄超出 EPIC 本研究的入选范围，个体适用性尚未获本研究验证。']
    if sex is not None:
        lines += [f'性别背景：{sex}（不参与均值）。']
    if targets:
        lines += ['', '## 假设目标值情景', '', TARGET_NOTE,
                  f"全部目标同时替换后的均值：{scenarios['targets']['global_age_years']:.2f} 岁；"
                  f"相对当前输入变化 {scenarios['targets']['global_age_delta']:+.2f} 岁。"]
    lines += ['', f'边界：{BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, {'global_age_years': result})
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
