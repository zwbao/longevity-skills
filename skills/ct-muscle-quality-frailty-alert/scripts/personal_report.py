"""Compare existing L3 noncontrast CT measurements with sex-specific S1 lines."""
import argparse
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import ALERTS, BOUNDARY, SLICE_THICKNESS_MM, UNITS

TITLE = 'CT 肌肉质量探索性衰弱预警线对照'
LABELS = {'below_line': '低于探索性预警线', 'on_line': '等于探索性预警线',
          'above_line': '高于探索性预警线'}


def calculate(values, sex):
    result = {}
    for key, stem, threshold_key in [('smd_hu', 'smd', 'smd_alert_hu'),
                                    ('nama_tama_pct', 'nama_tama', 'nama_tama_alert_pct')]:
        cutoff = ALERTS[sex][key]
        result[threshold_key] = cutoff
        value = values.get(key)
        result[key] = value
        if value is None:
            result[stem + '_position'] = None
        else:
            v, c = Decimal(str(value)), Decimal(str(cutoff))
            result[stem + '_position'] = 'below_line' if v < c else 'above_line' if v > c else 'on_line'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        # Keep the kit's validated source and exact declared conversion factor.
        # Binary multiplication otherwise places 0.2653 * 100 just below 26.53.
        values = {
            key: float(Decimal(str(skillkit.parse_number(source['value'])))
                       * Decimal(str(source['factor'])))
            for key, source in collected.sources.items()
        }
        problems = list(collected.problems)
    except (OSError, ValueError) as exc:
        values = {}
        problems = [skillkit.Problem('measurements', '测量表', 'file',
                                    f'测量表无法读取：{exc}。请提供 item,value,unit 三列的 CSV 或 TSV。')]
    if not any(key in values for key in UNITS) and not any(p.key in UNITS for p in problems):
        problems.append(skillkit.Problem('muscle_quality', 'CT 肌肉质量', 'missing',
                                        '至少需要一项现有 CT 测量：SMD（HU）或 NAMA/TAMA（%）；不从图片或其他肌肉指标估算。'))
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems.extend(skillkit.check_scalar(manifest, 'age', age))
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'value', '年龄必须是以岁计的有限数值。'))
    sexes = {'female': 'female', 'f': 'female', '女': 'female', '女性': 'female',
             'male': 'male', 'm': 'male', '男': 'male', '男性': 'male'}
    sex = sexes.get((args.sex or '').strip().lower())
    if sex is None:
        problems.append(skillkit.Problem('sex', '论文分层性别', 'missing' if not args.sex else 'value',
                                        '请提供论文使用的女性（female/女）或男性（male/男）分层，不能代选预警线。'))
    conditions = {'ct_noncontrast': (1, '请确认这是非增强（平扫）CT；增强或未知扫描不能直接套用。'),
                  'ct_level_l3': (1, '请确认测量为 L3 单轴位全腹肌群；其他层面或仅腰大肌不能代替。'),
                  'ct_slice_thickness_mm': (SLICE_THICKNESS_MM, '研究使用 5 mm 层厚；其他或未知层厚不在本工具适用范围。')}
    for key, (expected, message) in conditions.items():
        if key in values and values[key] != expected:
            problems.append(skillkit.Problem(key, skillkit.spec_by_key(manifest, key)['label_zh'], 'protocol', message))
    card = [f'# {TITLE}', '', *paper_card_lines(), '']
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 1)[1]
        path.write_text('\n'.join(card) + body, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values, sex)
    lines = card + ['## 你的结果', '', f"年龄 {age:g} 岁；按论文{'女性' if sex == 'female' else '男性'}分层。",
                    '已确认非增强腹部 CT、L3 全腹肌群单轴位及 5 mm 层厚。', '',
                    '| 指标 | 你的值 | 补图 S1 预警线 | 所在位置 |', '|---|---:|---:|---|']
    for key, stem, name in [('smd_hu', 'smd', 'SMD'), ('nama_tama_pct', 'nama_tama', 'NAMA/TAMA')]:
        value = values.get(key)
        shown = '未提供，不计算' if value is None else f'{value:.8g} {UNITS[key]}'
        position = result[stem + '_position']
        lines.append(f"| {name} | {shown} | {ALERTS[sex][key]:.2f} {UNITS[key]} | {LABELS[position] if position else '未计算'} |")
    lines += ['', '低于线表示数值处于该研究的较低肌肉质量一侧，可作为与医生讨论现有 CT 和老年综合评估的线索；高于线不等于正常或排除衰弱。',
              '两项结果分别显示，不能合并为总体阳性、衰弱等级或概率。论文没有规定等号属于哪侧，本工具单列“等于预警线”，判断前不做显示舍入。',
              '预警线是研究内 CFS≥6 者按性别计算的均值，不是 ROC 最优切点；未报告这些线的灵敏度、特异度或外部验证。',
              'SMD 是 SMA（NAMA＋LAMA）内的平均 CT 衰减值；NAMA/TAMA 是正常衰减肌肉面积占总腹肌面积的百分比。TAMA 包含肌间/肌内脂肪，不能用 SMA 作分母。',
              '本研究来自台湾单家三级医疗中心的老年就诊者，社区人群的适用性尚不确定。报告仅利用已有影像测量，不要求为此新增 CT。',
              '验证状态：draft（暂定）。四条预警线已逐项核对；图 3 两位女性有影像比例和临床评分，但没有个人预警分档标准输出。',
              '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
