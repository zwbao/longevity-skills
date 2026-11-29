"""Offline comparison with printed sex-specific ranges; no interpolation."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import BOUNDARY, METRICS, SCENARIO_NOTE, STATUSES, TABLE3, TITLE


def evaluate(sex, values):
    output = {}
    for key in METRICS:
        value = values.get(key)
        rows = TABLE3[sex][key]
        q = lo = hi = None
        status = 'not_measured'
        if value is not None:
            # Only remove floating-point multiplication noise from unit conversion.
            # 12 decimal places is far finer than any printed measurement precision.
            number = round(value, 12)
            status = 'table_gap'
            if number < min(r[0] for r in rows) or number > max(r[1] for r in rows):
                status = 'outside_table'
            for i, (lower, upper) in enumerate(rows, 1):
                if lower <= number <= upper:
                    q, lo, hi, status = i, lower, upper, 'matched'
                    break
        output.update({key + '_value': value, key + '_quintile': q,
                       key + '_range_low': lo, key + '_range_high': hi,
                       key + '_status': status})
    return output


def collect(path, manifest):
    try:
        found = skillkit.collect_file(path, manifest)
    except (OSError, ValueError) as exc:
        return {}, [skillkit.Problem('measurements', '测量表', 'file', f'无法读取测量表：{exc}')]
    problems = list(found.problems)
    for name in found.unmatched:
        problems.append(skillkit.Problem(name, name, 'unknown', f'无法识别项目「{name}」，请核对测试名称。'))
    for key, value in found.values.items():
        if METRICS[key]['unit'] == '1' and not value.is_integer():
            problems.append(skillkit.Problem(key, METRICS[key]['label'], 'integer', '次数必须是整数，不能用每分钟次数代替固定时长总次数。'))
    if not found.values and not problems:
        problems.append(skillkit.Problem('measurements', '体能成绩', 'missing', '至少提供一项已完成的标准化体能成绩；未测不能填零。'))
    return found.values, problems


def levers(sex, values, targets):
    current = evaluate(sex, values)
    payload = {'schema': 'longevity-levers/1', 'model': 'senior-fitness-quintiles',
               'model_zh': TITLE, 'current': current, 'sensitivity': [],
               'levers': [], 'note_zh': SCENARIO_NOTE}
    for key, value in values.items():
        metric = METRICS[key]
        payload['sensitivity'].append({
            'key': key, 'label_zh': metric['label'], 'unit': metric['unit'],
            'value': value, 'output_key': key + '_quintile', 'derivative': None,
            'quintile': current[key + '_quintile'], 'status': current[key + '_status'],
            'range_low': current[key + '_range_low'], 'range_high': current[key + '_range_high'],
            'note_zh': '离散查表，敏感度用当前匹配区间表示；空隙和区间外不给档位或导数。',
        })
        if key in targets:
            payload['levers'].append({
                'key': key, 'label_zh': metric['label'], 'unit': metric['unit'],
                'from': value, 'to': targets[key],
                'outputs': evaluate(sex, dict(values, **{key: targets[key]})),
            })
    if targets:
        payload['targets'] = {'values': targets, 'outputs': evaluate(sex, dict(values, **targets))}
    return payload


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'levers.json', 'problems.json', 'report.md'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems = collect(args.measurements, manifest)
    age = None
    try:
        age = None if args.age is None else skillkit.parse_number(args.age)
        problems.extend(skillkit.check_scalar(manifest, 'age', age))
    except ValueError:
        problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄须为有限数值，适用范围为 65–90 岁。'))
    sex = (args.sex or '').strip().lower()
    sex = {'男': 'male', '女': 'female', 'm': 'male', 'f': 'female'}.get(sex, sex)
    if sex not in TABLE3:
        problems.append(skillkit.Problem('sex', '论文分组性别', 'missing' if not sex else 'category', '须提供 male/female 或男/女；不推断分组。'))
    targets = {}
    if args.targets is not None:
        targets, target_problems = collect(args.targets, manifest)
        problems.extend(target_problems)
        for key in targets:
            if key not in values:
                problems.append(skillkit.Problem(key, METRICS[key]['label'], 'missing', '目标项目缺少当前成绩，不能比较。'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n', 2)[2]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM

    output = evaluate(sex, values)
    skillkit.write_result(args.out, manifest, output)
    scenarios = levers(sex, values, targets)
    (args.out / 'levers.json').write_text(json.dumps(scenarios, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f'年龄 {age:g} 岁；采用论文的{"男性" if sex == "male" else "女性"}分组。表格按性别分组，没有进一步按年龄分组。', '',
             '| 项目 | 你的成绩 | 原表分组 | 匹配的原始区间 | 状态 |',
             '|---|---:|---|---|---|']
    for key, metric in METRICS.items():
        unit = '次' if metric['unit'] == '1' else metric['unit']
        value, q = output[key + '_value'], output[key + '_quintile']
        shown = '未提供' if value is None else f'{value:g} {unit}'
        interval = '—' if q is None else f'{output[key + "_range_low"]:g} 至 {output[key + "_range_high"]:g} {unit}'
        group = '—' if q is None else f'Q{q}'
        lines.append(f'| {metric["label"]} | {shown} | {group} | {interval} | {STATUSES[output[key + "_status"]]} |')
    lines += ['', 'Q1 表示研究中表现最低的一组，Q5 表示最高的一组。起立行走时间越短，组别越高；其余项目数值越大，组别越高。',
              '分组人数并非严格各占五分之一，尤其单脚站立达到计时上限时存在大量并列成绩。Q5 不是第 100 百分位，也不是临床达标线。',
              '原表列的是各组已观测到的成绩范围。落入空隙或超出范围并不表示测量错误，但本报告不会插值、外推或强行分组；请保留原始成绩。',
              '不计算综合体能指数：论文未提供完整的性别特异原始成绩到百分位的映射及综合指数分组界值，不能把七项 Q 值相加替代。',
              '研究是在台湾社区老年人中进行的观察性随访，排除了部分限制体能的疾病；较高体能与较低死亡风险相关，但本结果不计算个人死亡概率，也不推断改善成绩后的收益。',
              '仅用于已完成的标准化测评记录，不能用 3 米 TUG 替代 8 英尺测试。踏步按双膝均达到个体标记高度的有效循环计数；柔韧性距离重叠为正、未触及为负。',
              '单脚站立按两次中较长值、上限 30 秒；起立行走按两次中较短值。补充方法称单脚成绩取整，但表 3 印有小数；本报告保留输入，不自行取整。']
    if targets:
        lines += ['', '## 假设目标成绩', '', SCENARIO_NOTE, '']
        for item in scenarios['levers']:
            key = item['key']
            q = item['outputs'][key + '_quintile']
            status = STATUSES[item['outputs'][key + '_status']]
            group = '无法分组' if q is None else f'Q{q}'
            lines.append(f'- {item["label_zh"]}：{item["from"]:g} → {item["to"]:g} {item["unit"]}，{group}（{status}）。')
    lines += ['', f'边界：{BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
