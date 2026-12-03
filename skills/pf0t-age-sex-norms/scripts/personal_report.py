#!/usr/bin/env python3
"""Normalize an existing Dysarthria Analyzer PF0T measurement; no audio processing."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, FEMALE_MIN_AGE, PROTOCOL, TITLE, UPPER_REFERENCE_Z, calculate


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex', help='论文模型分组 male 或 female')
    parser.add_argument('--protocol', help='核实测量方式后填写 dysan-sustained-a')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, UnicodeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            'measurements', '测量表', 'file', f'无法读取测量表：{exc}。请提供 marker,value,unit 三列表格。')])
    problems = list(collected.problems)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'number', '年龄须为有限的岁数。'))
    if args.sex not in ('male', 'female'):
        problems.append(skillkit.Problem('sex', '模型性别分组', 'category', '缺少或无法识别模型性别分组；论文只提供 male、female 两套参数，请核对记录后选择，不根据声音推断。'))
    if args.sex == 'female' and age is not None and age < FEMALE_MIN_AGE:
        problems.append(skillkit.Problem('age', '年龄', 'range', '论文女性样本为20–94岁；当前年龄不在范围内，不外推。'))
    pf0t = collected.values.get('pf0t_semitones')
    if pf0t == 0:
        problems.append(skillkit.Problem('pf0t_semitones', 'PF0T', 'range', 'PF0T须大于0。未检出震颤轨迹不能填0或极小值代替；请核实声学报告是否有可用的PF0T。'))
    if args.protocol != PROTOCOL:
        problems.append(skillkit.Problem(
            'protocol', '测量方式', 'protocol',
            '请确认输入是持续元音/a/、按论文Dysarthria Analyzer震颤追踪方法得到且经过质量检查的原始PF0T半音数值，'
            '再填写 --protocol dysan-sustained-a。普通录音、音高Hz、jitter、PAT、听感评分或已取对数的数值不能代替。'))
    card = [f'# {TITLE}', '', *paper_card_lines(), '']
    if problems:
        skillkit.write_problems(args.out, problems, TITLE, BOUNDARY.removeprefix('边界: '))
        skillkit.write_result(args.out, manifest, {s['key']: None for s in manifest['outputs']})
        lines = card + ['## 输入没有通过检查', '', '这次没有计算。']
        lines += [f'- {p.message_zh}' for p in problems]
        lines += ['', '需要的是个人声学分析报告中的原始PF0T（半音），无需寻找论文数据。', '', BOUNDARY]
        (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = calculate(pf0t, age, args.sex)
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'problems.json').unlink(missing_ok=True)
    band = '超过研究采用的上侧参考线' if outputs['pf0t_reference_band'] == 'above_reference' else '未超过研究采用的上侧参考线'
    sex_label = '男性' if args.sex == 'male' else '女性'
    lines = card + [
        '## 你的结果', '',
        f'年龄 {age:g} 岁，采用{sex_label}常模；输入 PF0T 为 {pf0t:g} 半音。',
        f'年龄、性别校正 z 分数：**{outputs["pf0t_z_score"]:.3f}**。',
        f'同年龄、同性别的模型参考中位数：{outputs["reference_pf0t_semitones"]:.4f} 半音。',
        f'参考比较：**{band}**（z > {UPPER_REFERENCE_Z:g} 时标记超过；等于时不标记）。', '',
        '## 怎样理解', '',
        'z 分数表示取自然对数后，测量值偏离相应常模多少个残差标准差；正数表示高于模型中心，负数表示低于模型中心。',
        '参考中位数不是治疗目标。上侧参考线不是患病概率，未超过也不能排除疾病。',
        '这是克罗地亚母语人群的横断面常模，没有独立疾病验证队列，不能把人群年龄差异解释为你未来的变化速度。',
        '原研究使用安静环境下的头戴式麦克风和持续元音录音。手机随意录音、连续说话或不同算法的读数可能不可比。',
        '常模排除了影响声音的疾病、吸烟史和酒精滥用等因素；已有声音疾病、相关用药或录音条件不同时，参考意义有限。',
        '版本为暂定：计算常数已核对，但论文没有同时印出个人输入及对应z分数的例子，尚未完成论文示例复现。', '',
        BOUNDARY,
    ]
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
