"""Compute only the paper's individualized PAEE cut-point, offline."""
import argparse
import csv
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ABSOLUTE_CUTPOINT, REFERENCE_WALK_PAEE, TITLE, BOUNDARY


def threshold(walking_paee):
    return walking_paee * ABSOLUTE_CUTPOINT / REFERENCE_WALK_PAEE


def main(argv=None):
    p = argparse.ArgumentParser(description=TITLE)
    p.add_argument('--measurements', type=Path)
    p.add_argument('--age', help='可选年龄，仅说明适用人群，不进入公式')
    p.add_argument('--sex', help='可选上下文，不进入公式')
    p.add_argument('--out', type=Path, default=Path('out'))
    args = p.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('result.json', 'problems.json', 'report.md'):
        (args.out / filename).unlink(missing_ok=True)
    try:
        data = skillkit.collect_file(args.measurements, manifest)
        issues = list(data.problems)
        issues.extend(skillkit.Problem('file', '测量文件', 'invalid', f'未识别项目：{x}')
                      for x in data.unmatched)
    except (OSError, ValueError, UnicodeError, csv.Error) as exc:
        data = None
        issues = [skillkit.Problem('file', '测量文件', 'invalid', f'无法读取测量文件：{exc}')]
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            issues.extend(skillkit.check_scalar(manifest, 'age', age))
        except ValueError:
            issues.append(skillkit.Problem('age', '年龄', 'invalid', '年龄必须是有限数值。'))
    card = [f'# {TITLE}', '', *paper_card_lines(), '']
    if issues:
        path = skillkit.write_problems(args.out, issues, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join(card) + body, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    walking = data.values['walking_paee_j_kg_min']
    value = threshold(walking)
    result = {'relative_mvpa_cutpoint_j_kg_min': value,
              'absolute_mvpa_cutpoint_j_kg_min': ABSOLUTE_CUTPOINT}
    skillkit.write_result(args.out, manifest, result)
    lines = card + [
        '## 你的强度切点', '',
        f'你提供的常速步行活动能耗率（扣除基础代谢）：{walking:g} J/kg/min。',
        f'按论文标定的相对 MVPA 切点：**{value:.2f} J/kg/min**。',
        f'论文的固定绝对 MVPA 切点：{ABSOLUTE_CUTPOINT:g} J/kg/min。', '',
        f'计算：步行 PAEE × {ABSOLUTE_CUTPOINT:g} / {REFERENCE_WALK_PAEE:g}。'
        '切点随个人步行强度变化，不表示该数值越高就越健康。',
        '仅用于与同样定义、同样处理方法得到的活动 PAEE 比较；不能直接套用手环热量、'
        '总能耗、步数、心率或六分钟步行距离。',
        '研究使用室内走廊、自选通常速度的改良六分钟步行测试，'
        '并非要求尽可能快走的测试。原始传感器信号需先由相应测量流程处理。', '',
        '验证状态：draft。已核对论文的均值归一化关系，尚无论文印出的个人算例可供复现。',
        '依据来自芬兰社区老年人的观察性随访，基线年龄为 75、80、85 岁。'
        '本报告不计算活动时长、活动段或未来步行能力。',
    ]
    if age is not None and age not in (75, 80, 85):
        lines += ['你的年龄不属于论文的三个基线年龄组，计算仅展示公式，不能视作该年龄的验证结果。']
    lines += ['', BOUNDARY, '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
