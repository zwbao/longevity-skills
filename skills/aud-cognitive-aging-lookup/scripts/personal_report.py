"""Offline lookup of printed total-composite cognitive aging equivalents."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, TABLE_3, TITLE, lookup


def render(result):
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的查表结果', '',
             f"年龄：{result['age_years']:g} 岁；终生 AUD 史：{'有' if result['lifetime_aud'] else '无'}。", '']
    if result['lifetime_aud']:
        lines += ['下列数值对应论文表 3 的总认知综合分关联，以同龄、无终生 AUD 史者为参照。', '',
                  '| 人群认知老化等效年数 | 人群估计的 95% 置信区间（年） |', '|---:|---:|',
                  f"| {result['equivalent_years']:.1f} | [{result['ci_lower_years']:.1f}, {result['ci_upper_years']:.1f}] |", '',
                  '这是组间认知分差折算的年数，不是你实际多老了这些年；置信区间不是个人预测区间。']
        if result['ci_lower_years'] <= 0:
            lines += ['按表中印出的精度，区间包含或触及零；不能据此确定你存在额外认知老化。']
        else:
            lines += ['该行人群估计的区间高于零，仍不能确定个人变化或因果效应。']
    else:
        lines += ['认知老化等效年数：0 年（参照定义）。论文未为参照组给出此差值的置信区间。',
                  '零不表示没有认知下降或痴呆风险，也不表示饮酒安全；无终生 AUD 史不等于终身不饮酒。']
    lines += ['', '终生 AUD 史指最严重饮酒时期符合论文定义的历史状态；现在不饮酒不消除既往史。不能用当前每周饮酒量或 AUDIT-C 分数代替。', '',
              '该研究来自美国 COGA 高风险家庭队列，结合长期饮酒史比较评估时不同年龄者的认知；未提供可验证的个人纵向认知预测或中国人群校准。', '',
              '只支持论文明确印出的七个年龄点，不将年龄四舍五入、插值或外推。未使用补表中精度有限的回归系数重建个人模型。', '',
              f'边界: {BOUNDARY}']
    return '\n'.join(lines)+'\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='45、50、55、60、65、70 或 75 岁；不舍入')
    parser.add_argument('--sex', help='可选 male/female；查表不按性别分层')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'problems.json'):
        (args.out/name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values, problems = collected.values, list(collected.problems)
        if collected.unmatched:
            problems.append(skillkit.Problem('measurements', '输入项目', 'unknown',
                            '无法识别项目：'+'、'.join(collected.unmatched)))
    except (OSError, ValueError, UnicodeError) as exc:
        values = {}
        problems = [skillkit.Problem('measurements', '输入文件', 'file', f'无法读取文件：{exc}')]
    history = values.get('lifetime_aud')
    if history is not None and history not in (0, 1):
        problems.append(skillkit.Problem('lifetime_aud', '终生 AUD 史', 'range',
                        '仅接受 0（无）或 1（有）；未知不能按 0 填写。'))
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
        if age is not None and age not in TABLE_3:
            problems.append(skillkit.Problem('age', '年龄', 'unsupported',
                            '论文仅印出 45、50、55、60、65、70、75 岁；此年龄没有查表结果，请保留真实年龄，不舍入。'))
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄须为有限数值，单位为岁。'))
    if args.sex is not None and args.sex not in ('male', 'female'):
        problems.append(skillkit.Problem('sex', '性别', 'parse', '可省略；若提供，仅接受 male 或 female。'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        skillkit.write_result(args.out, manifest, {s['key']: None for s in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    result = lookup(age, history)
    skillkit.write_result(args.out, manifest, result)
    (args.out/'report.md').write_text(render(result), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
