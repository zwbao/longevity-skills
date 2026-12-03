"""Offline postprocessing of study-specific cardiovascular AI ages."""
import argparse
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, LABELS, MAE_YEARS, MODALITIES

TITLE = '四模态心血管年龄差与加速模态计数'


def calculate(values):
    result = {}
    for modality in MODALITIES:
        # Decimal avoids treating 65.91 - 60 as greater than 5.91 because
        # of binary float cancellation. No rounding or epsilon cutoff.
        gap = (Decimal(str(values[f'{modality}_age_years']))
               - Decimal(str(values[f'{modality}_chronological_age_years'])))
        result[f'{modality}_gap_years'] = float(gap)
        result[f'{modality}_accelerated'] = int(gap > Decimal(str(MAE_YEARS[modality])))
    result['accelerated_count'] = sum(result[f'{m}_accelerated'] for m in MODALITIES)
    return result


def collect(path, manifest, age, sex):
    fallback = None
    try:
        collected = skillkit.collect_file(path, manifest)
        values, problems = dict(collected.values), list(collected.problems)
        for name in collected.unmatched:
            problems.append(skillkit.Problem(name, name, 'unknown',
                            f'无法识别「{name}」；请提供本研究对应模态的模型年龄和检查时实足年龄。'))
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        values = {}
        problems = [skillkit.Problem('file', '年龄文件', 'file', f'无法读取年龄表：{exc}')]
    if age is not None:
        try:
            fallback = skillkit.parse_number(age)
            age_problems = skillkit.check_scalar(manifest, 'age', fallback)
            problems += age_problems
            if age_problems:
                fallback = None
        except ValueError:
            problems.append(skillkit.Problem('age', '共用实足年龄', 'parse', '年龄必须是有限数值，单位为岁。'))
    filled = []
    if fallback is not None:
        for modality in MODALITIES:
            key = f'{modality}_chronological_age_years'
            # Never overwrite an invalid explicit value with the fallback.
            if key not in values and not any(p.key == key and p.kind != 'missing' for p in problems):
                values[key] = fallback
                filled.append(modality)
        problems = [p for p in problems if not (p.kind == 'missing' and p.key in values)]
    if sex is not None and sex not in ('male', 'female', '男', '女', '1', '0'):
        problems.append(skillkit.Problem('sex', '性别', 'value', '性别可省略，或填 male/男/1、female/女/0。'))
    return values, problems, filled


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='仅当缺少对应检查时年龄且检查为同次就诊时，填共用实足年龄（岁）')
    parser.add_argument('--sex', help='可选背景信息，不参与计算')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems, filled = collect(args.measurements, manifest, args.age, args.sex)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        first, *rest = report.read_text(encoding='utf-8').splitlines()
        report.write_text('\n'.join([first, '', *paper_card_lines(), '', *rest]) + '\n', encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f"符合论文加速定义的模态：**{result['accelerated_count']} / {len(MODALITIES)}**。", '',
             '| 模态 | 模型年龄（岁） | 检查时实足年龄（岁） | 年龄差（岁） | 论文阈值（岁） | 严格超过阈值 |',
             '|---|---:|---:|---:|---:|---|']
    for modality in MODALITIES:
        lines.append(f"| {LABELS[modality]} | {values[f'{modality}_age_years']:.8g} | "
                     f"{values[f'{modality}_chronological_age_years']:.8g} | "
                     f"{result[f'{modality}_gap_years']:+.8g} | {MAE_YEARS[modality]} | "
                     f"{'是' if result[f'{modality}_accelerated'] else '否'} |")
    lines += ['', '年龄差＝该模态模型年龄－该次检查的实足年龄。只有年龄差严格大于该模态阈值才计入；等于阈值不计入。',
              '阈值来自研究模型在人群中的平均绝对误差（MAE），不是你的测量误差或置信区间。',
              '以上结果以输入确实来自本研究模型为前提；不能用其他时钟、设备自带心血管年龄或常规检查指标替代。',
              '未超过阈值不代表没有心血管疾病；超过阈值也不等于患病。四个年龄差保留各自含义，不合成为全身生物年龄。']
    if filled:
        lines += ['', '以下模态采用 --age 提供的共用实足年龄：' + '、'.join(LABELS[m] for m in filled) +
                  '。仅适用于同次检查；不同日期应填写各自检查时年龄。']
    if args.sex is not None:
        lines.append('性别仅作背景，不改变年龄差或计数。')
    lines += ['', '研究对象来自英国生物样本库；模型在其他人群、设备和采集流程中的适用性尚需验证。'
              'All of Us 中核对的是遗传评分关联，不是这些影像模型或个人计数的外部验证。',
              '验证状态：预印本，未经同行评审；尚未复现论文印出的个人算例，详见技能验证记录。',
              '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
