"""Classify laboratory-reported D3Cr mass; never estimate it from DXA/BIA."""
import argparse
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ABSOLUTE_CUTS, RELATIVE_CUTS, POPULATION_AGES, BOUNDARY

TITLE = 'D3Cr 肌肉量三分位归档'


def tertile(value, cutpoints):
    return 1 if value < cutpoints[0] else 2 if value < cutpoints[1] else 3


def calculate(values):
    mass = Decimal(str(values['d3cr_muscle_mass_kg']))
    weight = Decimal(str(values['body_weight_kg']))
    ratio = mass / weight
    return {'d3cr_body_weight_ratio': float(ratio),
            'd3cr_body_weight_percent': float(ratio * 100),
            'absolute_tertile': tertile(mass, ABSOLUTE_CUTS),
            'relative_tertile': tertile(ratio, RELATIVE_CUTS)}


def main(argv=None):
    p = argparse.ArgumentParser(description=TITLE)
    p.add_argument('--measurements', type=Path)
    p.add_argument('--age')
    p.add_argument('--sex')
    p.add_argument('--postmenopausal')
    p.add_argument('--out', type=Path, default=Path('out'))
    args = p.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        problems = list(collected.problems)
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        collected = None
        problems = [skillkit.Problem('measurements', '测量表', 'file',
                    f'无法读取测量表：{exc}。请提供 marker,value,unit 三列 CSV 或 TSV。')]
    try:
        age = float(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, 'age', age))
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'value', '年龄必须是以岁为单位的数字。'))
    if (args.sex or '').strip().lower() not in ('female', 'f', '女', '女性'):
        problems.append(skillkit.Problem('sex', '性别', 'missing' if not args.sex else 'population',
                        '请确认性别为 female/女；本方法的参考组仅包含女性，不能用于男性。'))
    if (args.postmenopausal or '').strip().lower() not in ('yes', '是', '已绝经'):
        problems.append(skillkit.Problem('postmenopausal', '绝经状态', 'missing' if not args.postmenopausal else 'population',
                        '请确认已绝经（--postmenopausal yes）；不能由年龄自动推断绝经状态。'))
    if not problems and collected.values['d3cr_muscle_mass_kg'] >= collected.values['body_weight_kg']:
        problems.append(skillkit.Problem('d3cr_muscle_mass_kg', 'D3Cr肌肉量', 'value',
                        '肌肉量必须小于总体重，请检查单位及是否误用了其他体成分指标。'))
    card = [f'# {TITLE}', '', *paper_card_lines(), '']
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join(card) + body, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    values = collected.values
    result = calculate(values)
    labels = {1: 'T1（研究内较低组）', 2: 'T2（研究内中间组）', 3: 'T3（研究内较高组）'}
    a, b = ABSOLUTE_CUTS
    c, d = RELATIVE_CUTS
    lines = card + ['## 你的结果', '', f'已确认：绝经后女性，年龄 {age:g} 岁。',
        f"D3Cr 肌肉量 {values['d3cr_muscle_mass_kg']:g} kg，体重 {values['body_weight_kg']:g} kg。", '',
        '| 指标 | 本次数值 | 研究分组 |', '|---|---:|---|',
        f"| 绝对 D3Cr 肌肉量 | {values['d3cr_muscle_mass_kg']:g} kg | {labels[result['absolute_tertile']]} |",
        f"| D3Cr 肌肉量 / 体重 | {result['d3cr_body_weight_ratio']:.8g}（{result['d3cr_body_weight_percent']:.6g}%） | {labels[result['relative_tertile']]} |", '',
        f'补表 S1 的绝对量分档：T1 < {a} kg；T2 ≥ {a} 且 < {b} kg；T3 ≥ {b} kg。',
        f'表 1 的相对量分档：T1 < {c}；T2 ≥ {c} 且 < {d}；T3 ≥ {d}。',
        '按未显示舍入的数值判断，等于切点归入较高组。两种分档独立报告，可能不一致。', '',
        '## 如何理解', '',
        '这些是美国 WHI 绝经后老年女性样本内部的三分位组，不是正常范围或肌少症诊断标准。研究中较低的相对肌肉量与更多自报功能受限相关；归入较高组也不能排除功能问题。',
        '输入必须是实验室已报告的 D3Cr 稀释法全身骨骼肌质量。体脂秤/BIA 肌肉量、DXA 瘦体重、四肢瘦体重和尿肌酐不能直接代替。',
        '研究为横断面分析；家访体能测量与 D3Cr 测量存在时间间隔，不能据此判断因果、未来失能风险或增肌减重的效果。年龄、性别及绝经状态只检查适用范围，不改变切点。',
        '验证状态：仍在验证。已核对切点并测试边界、单位和输入错误，但正文及全部补充材料未提供个人肌肉量与体重对应输出的算例。']
    if not POPULATION_AGES[0] <= age <= POPULATION_AGES[1]:
        lines += [f'适用性提示：你的年龄超出研究观察年龄 {POPULATION_AGES[0]}–{POPULATION_AGES[1]} 岁；这里只作参考组归档，不能视为该年龄段已验证的分层。']
    lines += ['', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
