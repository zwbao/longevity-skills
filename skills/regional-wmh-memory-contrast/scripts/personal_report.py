#!/usr/bin/env python3
"""Translate a within-region volume contrast using published interaction slopes."""
import argparse
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, MM3_PER_ML, MODELS, SHIFT_MM3, TITLE, VOLUME_RANGE


def calculate(current_ml, reference_ml, model):
    for volume in (current_ml, reference_ml):
        if not math.isfinite(volume) or not VOLUME_RANGE[0] <= volume <= VOLUME_RANGE[1]:
            raise ValueError('区域体积必须在支持的范围内')
    spec = MODELS[model]
    difference = math.log10(MM3_PER_ML * current_ml + SHIFT_MM3) - math.log10(
        MM3_PER_ML * reference_ml + SHIFT_MM3)
    endpoints = sorted(slope * difference for slope in spec['ci'])
    return {'model': model, 'log10_volume_difference': difference,
            'contrast_sd': spec['beta'] * difference,
            'contrast_ci_low_sd': endpoints[0], 'contrast_ci_high_sd': endpoints[1]}


def read_volumes(path, manifest):
    try:
        collected = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [skillkit.Problem('measurements', '区域WMH体积表', 'file', f'无法读取输入表：{exc}')]
    problems = list(collected.problems)
    for name in collected.unmatched:
        problems.append(skillkit.Problem('measurements', '区域WMH体积表', 'unmatched',
            f'无法识别「{name}」；需要当前和参照的同一双侧区域体积，不能用全脑体积或Fazekas评分代替。'))
    return collected.values, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--model')
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    for filename in ('result.json', 'report.md', 'problems.json'):
        (out / filename).unlink(missing_ok=True)
    values, problems = read_volumes(args.measurements, manifest)
    if args.model not in MODELS:
        problems.append(skillkit.Problem('model', '区域与研究模型', 'missing' if args.model is None else 'value',
            '必须指定 --model ehbs_frontal_layer4（额叶第4层）或 nacc_parietal_layer3（顶叶第3层）；不能根据族群或系数大小选模型。'))
    if args.age is not None:
        try:
            problems.extend(skillkit.check_scalar(manifest, 'age', float(args.age)))
        except ValueError:
            problems.append(skillkit.Problem('age', '年龄', 'value', '年龄应为数值，单位为岁。'))
    if args.sex is not None and args.sex not in ('male', 'female', '男', '女'):
        problems.append(skillkit.Problem('sex', '性别', 'value', '性别仅接受 male、female、男或女；不参与差值计算。'))
    header = [f'# {TITLE}', '', *paper_card_lines(), '']
    if problems:
        report = skillkit.write_problems(out, problems, TITLE, BOUNDARY)
        body = report.read_text(encoding='utf-8').split('\n', 2)[2]
        report.write_text('\n'.join(header) + '\n' + body, encoding='utf-8')
        skillkit.write_result(out, manifest, {spec['key']: None for spec in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    current = values['wmh_volume_ml']
    reference = values['reference_wmh_volume_ml']
    spec = MODELS[args.model]
    result = calculate(current, reference, args.model)
    body = ['## 你的体积对比', '',
        f"采用 **{spec['label']}** 的模型，记忆量表为 {spec['memory']}。",
        f'当前体积：{current:g} mL；参照体积：{reference:g} mL。两者必须来自相同双侧分区和可比的处理流程。',
        f"取对数后的体积差：{result['log10_volume_difference']:+.6f}。",
        f"这段体积差对应的**研究族群间关联变化之差**为 **{result['contrast_sd']:+.4f} 个队列记忆标准差**。",
        f"由交互系数的95%置信区间换算：[{result['contrast_ci_low_sd']:+.4f}, {result['contrast_ci_high_sd']:+.4f}]。这是系数不确定性区间，不是个人预测区间。", '',
        '结果的含义是：对同一段体积差，论文中非西班牙裔非裔美国人（NHA）的记忆关联变化，减去非西班牙裔白人（NHW）的记忆关联变化。负数表示前者更负，正数表示前者更正。它不是两个族群在某一体积下的记忆分数差，也不是你的记忆分数。', '',
        '这里只计算相同协变量条件下的体积项对比；年龄、性别、教育、颅内容积及NACC的扫描仪因素均保持不变。可选年龄与性别只做输入检查，不用于重新拟合或个体化校准。', '',
        '研究对象是基线认知正常的美国老年人。族群来自自我认同，并非遗传分型；观察差异不能解释为族群固有的生物学差异，也不能直接外推到中国人群、其他族群或已有认知障碍的人。',
        'HABS-HD 未检出相应族群差异；EHBS 与 NACC 的脑区和记忆量表不同，这两个模型不能合并、相加或按系数大小择优。', '',
        '体积必须按论文的四层、四脑叶 bullseye 分区得到；普通MRI文字报告、全脑WMH体积、Fazekas评分和单侧体积不够。分割与配准误差不在上述区间内。',
        '即使输入来自前后两次MRI，计算仍使用横断面斜率，不是随访记忆变化的预测。零体积可以作为明确标注的数学参照，不表示推荐目标；相同体积得到零差值也不表示脑部健康或没有风险。', '',
        '预印本，未经同行评审。未复现论文印出的完整个人输入—输出算例；当前计算为暂定的关联换算。', '',
        f'边界: {BOUNDARY}', '']
    (out / 'report.md').write_text('\n'.join(header + body), encoding='utf-8')
    skillkit.write_result(out, manifest, result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
