#!/usr/bin/env python3
"""Within-person PM contrast from printed, IQR-scaled mixed-model coefficients."""
import argparse
import copy
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, COEFFICIENTS, INPUT_KEYS, INPUT_RANGE, IQR, LABELS, TITLE


def calculate(daily, usual, pollutant):
    if pollutant not in IQR:
        raise ValueError('不支持的颗粒物类型')
    if any(not math.isfinite(x) or not INPUT_RANGE[0] <= x <= INPUT_RANGE[1] for x in (daily, usual)):
        raise ValueError('个人颗粒物浓度不在输入范围内')
    delta = daily - usual
    z = delta / IQR[pollutant]
    return {'pm_deviation_ng_l': delta, 'pm_deviation_iqr': z,
            **{k: linear * z + quadratic * z * z
               for k, (linear, quadratic) in COEFFICIENTS[pollutant].items()}}


def read_input(path, manifest, target=False):
    spec = copy.deepcopy(manifest)
    if target:
        spec['inputs'] = [x for x in spec['inputs'] if x['key'] == INPUT_KEYS[0]]
    try:
        collected = skillkit.collect_file(path, spec)
    except (OSError, ValueError) as exc:
        return {}, [skillkit.Problem('', '', 'file', f'无法读取测量文件：{exc}')]
    problems = list(collected.problems)
    for name in collected.unmatched:
        problems.append(skillkit.Problem('', '', 'unmatched', f'无法识别「{name}」。目标表只接受当天个人暴露；基准均值固定。' if target else f'无法识别「{name}」。需要个人日均暴露和本人同期均值，不能用 AQI 或地区监测值替代。'))
    if target:
        problems = [skillkit.Problem(p.key, p.label, p.kind, '目标文件：' + p.message_zh) for p in problems]
    return collected.values, problems


def levers(daily, usual, pollutant, target):
    current = calculate(daily, usual, pollutant)
    z = current['pm_deviation_iqr']
    sensitivities = []
    for key, value, sign in [(INPUT_KEYS[0], daily, 1), (INPUT_KEYS[1], usual, -1)]:
        sensitivities.append({'key': key, 'unit': 'ng/L', 'value': value,
            'output_change_per_unit': {k: sign * (a + 2*b*z) / IQR[pollutant]
                                      for k, (a, b) in COEFFICIENTS[pollutant].items()}})
    result = {'schema': 'longevity-levers/1', 'model': 'personal_pm_movement_difference',
              'model_zh': TITLE, 'pollutant': pollutant, 'current': current,
              'sensitivity': sensitivities, 'levers': [],
              'note_zh': '只比较同一人、同一颗粒物、同一固定同期均值的暴露情景；均值敏感度用于审计，不作为目标。并非干预收益或建议目标。' + BOUNDARY}
    if target is not None:
        projected = calculate(target, usual, pollutant)
        change = {k: projected[k] - current[k] for k in LABELS}
        result['targets'] = {'values': {INPUT_KEYS[0]: target}, 'outputs': projected, 'change': change}
        result['levers'] = [{'key': INPUT_KEYS[0], 'unit': 'ng/L', 'from': daily, 'to': target,
                             'outputs': projected, 'change': change}]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age', type=float)
    parser.add_argument('--sex', help='可选背景信息，不进入差值公式')
    parser.add_argument('--pollutant', default='pm25', help='pm25（默认）或 pm10（探索性）')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('result.json', 'problems.json', 'levers.json', 'report.md'):
        (args.out / filename).unlink(missing_ok=True)
    values, problems = read_input(args.measurements, manifest)
    problems += skillkit.check_scalar(manifest, 'age', args.age)
    if args.pollutant not in IQR:
        problems.append(skillkit.Problem('pollutant', '颗粒物类型', 'category', '颗粒物类型必须是 pm25 或 pm10。'))
    target = None
    if args.targets is not None:
        targets, issues = read_input(args.targets, manifest, target=True)
        problems += issues
        target = targets.get(INPUT_KEYS[0])
    header = [f'# {TITLE}', '', *paper_card_lines(), '']
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 2)[2]
        path.write_text('\n'.join(header) + '\n' + body, encoding='utf-8')
        skillkit.write_result(args.out, manifest, {x['key']: None for x in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    daily, usual = (values[k] for k in INPUT_KEYS)
    result = calculate(daily, usual, args.pollutant)
    scenarios = levers(daily, usual, args.pollutant, target)
    name = 'PM2.5' if args.pollutant == 'pm25' else 'PM10（探索性）'
    body = ['## 你的结果', '',
            f'颗粒物：{name}；当天个人日均暴露 {daily:g} μg/m³，本人同期均值 {usual:g} μg/m³。',
            f"当天偏差 {result['pm_deviation_ng_l']:+.3f} μg/m³，相当于研究样本的 {result['pm_deviation_iqr']:+.3f} 个 IQR。", '',
            '以下是同一人在其他条件保持不变时，相对通常暴露对应的次日模型差值；正数表示更多，负数表示更少。', '',
            '| 活动 | 次日关联差值 |', '|---|---:|']
    for key, label in LABELS.items():
        unit = '步/日' if key == 'step_difference' else '分钟/日'
        body.append(f'| {label} | {result[key]:+.2f} {unit} |')
    body += ['', '模型没有给出你的次日总步数或总活动时间。各活动单独建模，差值不必相加为零，也不能把两种颗粒物的结果相加。',
             '系数来自英国较低污染环境下的短期观察；中高强度活动关联未达统计显著，PM2.5 久坐关联也未达统计显著。',
             '不生成个人置信区间：补表没有提供二次模型线性项与二次项的协方差，也没有个人预测所需的随机效应及误差参数。',
             '个人日均暴露应包含夜间卧室读数；本人均值应来自同一监测期的日均值（论文最多五个完整日），不能用人群均值或地区 AQI 替代。',
             '输入采用 ng/L，它与 μg/m³ 数值完全相同；这是空气中颗粒物的质量浓度，不是血液检测结果。']
    if not 50 <= args.age <= 85:
        body += ['', '年龄超出研究的 50–85 岁范围；这里仅作公式演算，适用性未经验证。']
    if abs(result['pm_deviation_iqr']) > 1 or (target is not None and abs((target-usual)/IQR[args.pollutant]) > 1):
        body += ['', '当前或目标偏差超过一个样本 IQR，超出正文主要展示的对比尺度。论文未公布完整暴露范围，不能把输入允许范围视为验证范围；二次曲线的转折不代表健康收益。']
    if args.pollutant == 'pm10':
        body += ['', 'PM10 中高强度活动复现缺口：在 +1 IQR 时，补表 S1 的整数系数合计为 −1 分钟，正文表 2 为 −2 分钟，相差 1 分钟；本报告保留补表原系数，未反推或修正。PM10 传感器准确度更低，属于探索性分析。']
    if target is not None:
        body += ['', '## 目标情景', '', f'固定本人同期均值 {usual:g} μg/m³，将当天个人暴露设为 {target:g} μg/m³：', '',
                 '| 活动 | 相对通常暴露 | 相对当前情景的变化 |', '|---|---:|---:|']
        for key, label in LABELS.items():
            unit = '步/日' if key == 'step_difference' else '分钟/日'
            body += [f"| {label} | {scenarios['targets']['outputs'][key]:+.2f} {unit} | {scenarios['targets']['change'][key]:+.2f} {unit} |"]
        body += ['', '这是模型情景，不是推荐暴露目标，也不说明改变暴露会使你的活动量改变这么多。']
    body += ['', f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(header + body), encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
