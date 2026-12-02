"""Offline differences of participant-standardized n-back pupil means."""
import argparse
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, CONTRASTS

TITLE = 'VR工作记忆任务瞳孔反应差值'


def calculate(values):
    return {key: float(Decimal(str(values[high])) - Decimal(str(values[low])))
            for key, (high, low) in CONTRASTS.items() if high in values and low in values}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='可选背景信息；不参与计算，不作年龄校正')
    parser.add_argument('--sex', help='可选背景信息；不参与计算，不作性别校正')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values, problems = dict(collected.values), list(collected.problems)
        problems += [skillkit.Problem(name, name, 'unknown', f'无法识别项目「{name}」。请提供已标准化的条件均值。')
                     for name in collected.unmatched]
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        values = {}
        problems = [skillkit.Problem('file', '测量文件', 'file', f'无法读取测量文件：{exc}')]
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        report.write_text('\n'.join(paper_card_lines()) + '\n\n' + report.read_text(encoding='utf-8'), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    lines = [*paper_card_lines(), '', f'# {TITLE}', '', '## 你的结果', '',
             '以下数值以你提供的同一次VR任务、同一套个人z标准化后的条件均值为前提；单位为无量纲z分数。', '',
             '| 输入条件 | 标准化瞳孔均值 |', '|---|---|']
    lines += [f"| {spec['label_zh']} | {values[spec['key']]:.6g} |" for spec in manifest['inputs'] if spec['key'] in values]
    lines += ['', '| 差值 | 结果（z分数） |', '|---|---|']
    lines += [f"| {spec['label_zh']} | {result[spec['key']]:.6g} |" for spec in manifest['outputs'] if spec['key'] in result]
    lines += ['', '主要读出为2-back减0-back。正值表示高负荷条件的标准化瞳孔均值较大，负值表示较小；'
              '零只是两项均值相等，不是健康或患病切点。可选的相邻负荷差值只用于描述反应形状。',
              '这些结果不含年龄或性别校正，也不提供正常范围或认知障碍分档。'
              '不能把不同访视、不同设备或各条件分别标准化的数值直接相减后作同样解释。',
              '需要测量人员先完成信号清理、个人时间序列标准化、区块均值及同条件区块均值汇总；'
              '毫米直径、像素、百分比变化、任务正确率和反应时间都不能替代这些输入。',
              '验证状态：预印本，未经同行评审（draft）。已核对论文印出的相邻负荷差值；'
              '未复现直接给出2-back、0-back输入及差值输出的个人算例，原始患者数据不公开。',
              '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
