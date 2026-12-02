"""Within-person PM contrast, using frozen medRxiv v1 rounded coefficients."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import COEFFICIENTS, IQR, LABELS, PM_KEYS

TITLE = '个人颗粒物暴露与次日活动关联差值'
BOUNDARY = ('这是预印本人群观察关联的公式换算，不是个人次日活动预测、因果效应、'
            '空气安全阈值或运动处方；不能据此开始、停用或调整药物。')


def evaluate(values, pollutant):
    delta = values[PM_KEYS[0]] - values[PM_KEYS[1]]
    x = delta / IQR[pollutant]
    outputs = {'pollutant': pollutant, 'pm_deviation_ng_l': delta, 'pm_deviation_iqr': x,
               'applicability': 'printed_contrast_interval' if -1e-12 <= x <= 1 + 1e-12
               else 'beyond_printed_contrast'}
    outputs.update({key: linear * x + quadratic * x * x
                    for key, (linear, quadratic) in COEFFICIENTS[pollutant].items()})
    return outputs


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, target=False):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem('input', 'file', f'无法读取输入表：{exc}')]
    problems = [p for p in data.problems if not (target and p.kind == 'missing')]
    if data.unmatched:
        problems.append(problem('input', 'unknown', '未识别的项目：' + '、'.join(data.unmatched)))
    if target:
        if PM_KEYS[1] in data.values:
            problems.append(problem(PM_KEYS[1], 'target', '监测期均值是固定参照，目标文件只接受当日日均。'))
        if not data.values and not problems:
            problems.append(problem('targets', 'missing', '目标文件为空，请填写个人PM当日日均目标。'))
    return data.values, problems


def make_levers(values, targets, pollutant, manifest):
    current = evaluate(values, pollutant)
    specs = {s['key']: s for s in manifest['inputs']}
    sensitivity = []
    for key, sign in zip(PM_KEYS, (1, -1)):
        derivatives = {k: sign * (a + 2 * b * current['pm_deviation_iqr']) / IQR[pollutant]
                       for k, (a, b) in COEFFICIENTS[pollutant].items()}
        sensitivity.append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': 'ng/L',
                            'value': values[key], 'output_change_per_unit': derivatives,
                            'modifiable': key == PM_KEYS[0]})
    result = {'schema': 'longevity-levers/1', 'model': manifest['name'], 'model_zh': TITLE,
              'pollutant': pollutant, 'current': current, 'sensitivity': sensitivity,
              'levers': [], 'note_zh': BOUNDARY}
    if targets:
        moved = evaluate(dict(values, **targets), pollutant)
        key = PM_KEYS[0]
        result['targets'] = {'values': targets, 'outputs': moved,
                             'applicability': moved['applicability'],
                             'note_zh': '固定个人监测期均值的假设情景；不是改变暴露后的效果承诺。'}
        result['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': 'ng/L',
                                 'from': values[key], 'to': targets[key], 'outputs': moved,
                                 'change': {k: moved[k] - current[k] for k in LABELS}})
    return result


def add_results(lines, outputs):
    lines += ['', '| 次日结局 | 相对平常暴露的关联差值 |', '| --- | ---: |']
    for key, label in LABELS.items():
        lines.append(f'| {label} | {outputs[key]:+.2f} |')
    if outputs['applicability'] == 'beyond_printed_contrast':
        lines += ['', '外推提示：此偏差超出论文印出的零至正一IQR比较区间。'
                  '这里仍按同一多项式计算；该区间不是拟合数据范围或安全阈值，'
                  '大幅偏差下的曲线回转不能解释为污染有益。']


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--pollutant', help='pm25 或 pm10')
    parser.add_argument('--source', help='personal：个人监测日均，含夜间卧室读数')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'levers.json', 'problems.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
    except ValueError:
        problems.append(problem('age', 'parse', '年龄需要有限数值。'))
    if args.pollutant not in IQR:
        problems.append(problem('pollutant', 'choice', '请选择pm25或pm10，并核对文件内两项浓度属于同一污染物。'))
    if args.source != 'personal':
        problems.append(problem('source', 'source', '需要个人监测的完整日均（含夜间卧室读数）；确认后使用--source personal，不能使用城市监测值或AQI。'))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest, target=True)
        problems += target_problems
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1].replace('边界: ', '边界：')
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    outputs = evaluate(values, args.pollutant)
    levers = make_levers(values, targets, args.pollutant, manifest)
    pollutant = 'PM2.5' if args.pollutant == 'pm25' else 'PM10'
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 个人暴露情景', '',
             f'污染物：{pollutant}；年龄：{age:g}岁。',
             f'个人当日日均：{values[PM_KEYS[0]]:g} μg/m³；同一监测期个人均值：{values[PM_KEYS[1]]:g} μg/m³。',
             f'当日偏差：{outputs["pm_deviation_ng_l"]:+.3f} μg/m³，约为研究IQR的{outputs["pm_deviation_iqr"]:+.3f}倍。',
             '输入采用ng/L，和论文的μg/m³数值完全相同。',
             '正数表示模型中比平常暴露对应的次日更多，负数表示更少；不是你实际会增减的活动量。']
    add_results(lines, outputs)
    lines += ['', '模型保持年龄、性别、天气、星期及个人均值等条件固定；相同条件的差值不需要截距。',
              '系数经论文取整；没有足够的协方差信息生成任意偏差下的置信区间。'
              'MVPA未检出明确关联，PM2.5久坐关联也未达到统计显著。',
              '研究是短期、低污染背景下的英国便利样本，没有独立个体预测验证。'
              '两种PM须分别计算，不能相加；单独拟合的活动时间差值也不强制合计为零。']
    if args.pollutant == 'pm10':
        lines += ['PM10是探索分析，低成本光学传感器对粗颗粒分辨有限。'
                  'S1取整MVPA系数在正一IQR时算得−1分钟，Table 2为−2分钟；此处忠实使用S1系数。']
    if targets:
        lines += ['', '## 目标情景', '',
                  f'你提供的当日日均目标：{targets[PM_KEYS[0]]:g} μg/m³。个人监测期均值保持不变。',
                  '这里只代入你提供的情景，不建议采用某个目标，也不预测干预收益。']
        add_results(lines, levers['targets']['outputs'])
    lines += ['', f'边界：{BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'levers.json').write_text(json.dumps(levers, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
