"""Offline score-to-survival translation; Python standard library only."""
import argparse
import copy
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, SCORE_KEY, SCORE_RANGE, sensitivity, survival_percent


def problem(key, text, kind='value'):
    return skillkit.Problem(key, key, kind, text)


def collect(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, UnicodeError) as exc:
        return {}, [problem('file', f'无法读取输入表：{exc}', 'file')]
    problems = list(collected.problems)
    problems.extend(problem(name, f'无法识别项目「{name}」；这里只接收已有的 VACS-CCI 总分。', 'unknown')
                    for name in collected.unmatched)
    return collected.values, problems


def calculate(score):
    return {'survival_10y_pct': survival_percent(score)}


def levers(score, targets):
    current = calculate(score)
    data = {
        'schema': 'longevity-levers/1', 'model': 'vacs-cci-survival',
        'model_zh': 'VACS-CCI 十年生存率近似（验证草稿）',
        'current': {SCORE_KEY: score, **current},
        'sensitivity': [{'key': SCORE_KEY, 'label_zh': 'VACS-CCI 总分',
                         'unit': 'score', 'value': score,
                         'method': 'analytic_derivative',
                         'survival_10y_pct_per_unit': sensitivity(score)}],
        'levers': [],
        'note_zh': ('这是改变总分的数学情境，不说明哪些化验或诊断可以改变，'
                    '不证明降分会延长寿命，也不提供目标分数。' + BOUNDARY),
    }
    if SCORE_KEY in targets:
        target = targets[SCORE_KEY]
        moved = calculate(target)
        delta = moved['survival_10y_pct'] - current['survival_10y_pct']
        data['levers'] = [{'key': SCORE_KEY, 'label_zh': 'VACS-CCI 总分',
                           'unit': 'score', 'from': score, 'to': target, **moved,
                           'survival_10y_delta_pct': delta}]
        data['targets'] = {'values': targets, **moved,
                           'survival_10y_delta_pct': delta}
    return data


def main():
    parser = argparse.ArgumentParser(description='VACS-CCI 总分对应的十年生存率近似')
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='可选：实足年龄，岁；仅核对研究范围')
    parser.add_argument('--sex', help='可选：male/female 或男/女；仅作背景记录')
    parser.add_argument('--targets', type=Path, help='可选：假设的 VACS-CCI 总分，列格式同测量文件')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'problems.json', 'levers.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
        except ValueError:
            problems.append(problem('age', '年龄须为有限数字，单位为岁。', 'parse'))
        problems.extend(skillkit.check_scalar(manifest, 'age', age))
    sex = None
    if args.sex is not None:
        sex = {'male': '男', 'female': '女', '男': '男', '女': '女'}.get(args.sex.strip().lower())
        if sex is None:
            problems.append(problem('sex', '性别请填 male/female 或男/女；不推断。'))
    targets = {}
    if args.targets is not None:
        target_manifest = copy.deepcopy(manifest)
        # Only the total score is an allowable scenario input. Profile fields
        # stay outside measurements; unknown target rows are rejected.
        for spec in target_manifest['inputs']:
            spec['required'] = False
        targets, target_problems = collect(args.targets, target_manifest)
        problems.extend(target_problems)
        if not targets and not target_problems:
            problems.append(problem('targets', '目标表为空；请提供假设总分或省略 --targets。', 'missing'))
    header = ['# VACS-CCI 十年生存率报告', '', *paper_card_lines(), '',
              '验证状态：草稿。附录拟合公式未在印刷舍入容差内复现部分表格数值；以下仅为原公式近似。', '']
    if problems:
        skillkit.write_problems(args.out, problems, 'VACS-CCI 十年生存率报告', BOUNDARY)
        body = skillkit.problems_markdown(problems, 'VACS-CCI 十年生存率报告', BOUNDARY).split('\n', 2)[2]
        (args.out / 'report.md').write_text('\n'.join(header) + '\n' + body, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    score = values[SCORE_KEY]
    outputs = calculate(score)
    scenario = levers(score, targets)
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = header + ['## 你的结果', '', f'你提供的 VACS-CCI 总分：{score:g} 分。',
                      f"按附录公式估计，十年生存率约为 {outputs['survival_10y_pct']:.1f}%。",
                      '这是历史队列模型的概率近似，不是还能活多少年的估计，也没有个人置信区间。',
                      '总分必须来自 VACS-CCI；普通 Charlson 指数、VACS 1.0 或 VACS 2.0 分数不能代入。',
                      f'本实现只接受表 2 和附录 3 已列示中位总分的覆盖区间 {SCORE_RANGE[0]}–{SCORE_RANGE[1]} 分；'
                      '这是实现的外推限制，不是临床分档。']
    if age is not None:
        lines.append(f'背景年龄：{age:g} 岁；不再重复计入已有总分。')
    else:
        lines.append('未提供年龄，尚未核对是否在原研究 30–90 岁范围内。')
    if sex is not None:
        lines.append(f'背景性别：{sex}；此评分换算方程本身不另加性别项。')
    lines += ['原研究对象是美国退伍军人就诊人群，女性较少；普通人群的适用性仍有限。']
    if targets:
        target = scenario['targets']
        lines += ['', '## 你提供的假设情境', '',
                  f"若总分为 {targets[SCORE_KEY]:g}，原公式给出的十年生存率约为 {target['survival_10y_pct']:.1f}%，"
                  f"与当前相差 {target['survival_10y_delta_pct']:+.1f} 个百分点。",
                  scenario['note_zh']]
    lines += ['', f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
