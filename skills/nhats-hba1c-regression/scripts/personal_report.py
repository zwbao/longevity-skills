"""Compute the two printed NHATS association models without refitting."""
import argparse
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE_CUTS, BOUNDARY, COEFFICIENTS, INTERCEPTS,
                     OUTPUT_KEYS, SCREEN_THRESHOLD, TARGET_NOTE, TITLE)


def estimate(v):
    terms = {k: v[k] for k in COEFFICIENTS if k in v}
    terms.update(homebound_full=int(v['homebound_code'] == 2),
                 homebound_semi=int(v['homebound_code'] == 1),
                 age75=int(AGE_CUTS[0] <= v['age'] < AGE_CUTS[1]),
                 age85=int(v['age'] >= AGE_CUTS[1]),
                 race_black=int(v['race_code'] == 1),
                 race_hispanic=int(v['race_code'] == 2),
                 race_other=int(v['race_code'] == 3),
                 depression=int(v['phq2_score'] >= SCREEN_THRESHOLD),
                 anxiety=int(v['gad2_score'] >= SCREEN_THRESHOLD))
    return {key: INTERCEPTS[i] + sum(COEFFICIENTS[k][i] * terms[k] for k in COEFFICIENTS)
            for i, key in enumerate(OUTPUT_KEYS)}


def problem(key, message, kind='input'):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest):
    try:
        return skillkit.collect_file(Path(path) if path else None, manifest)
    except (OSError, ValueError, UnicodeError) as exc:
        return skillkit.Collected(problems=[problem('measurements', f'无法读取文件：{exc}', 'file')])


def scalar(manifest, key, raw, problems):
    if raw is None:
        problems.extend(skillkit.check_scalar(manifest, key, None))
        return None
    try:
        value = skillkit.parse_number(raw)
    except ValueError:
        problems.append(problem(key, f'{key} 需要有限数值。', 'parse'))
        return None
    errors = skillkit.check_scalar(manifest, key, value)
    problems.extend(errors)
    return None if errors else value


def integers(values):
    return [problem(k, f'{k} 必须为整数，不能将小数舍入后代入。', 'range')
            for k, value in values.items() if k != 'age' and not float(value).is_integer()]


def levers(values, targets, manifest):
    current = estimate(values)
    sensitivity = []
    for spec in manifest['inputs']:
        key = spec['key']
        if key == 'eligible':
            continue  # Eligibility is a gate, not a predictor.
        # Discrete contrasts avoid pretending nominal categories have a derivative.
        choices = [65, 75, 85] if key == 'age' else range(int(spec['range'][0]), int(spec['range'][1])+1)
        contrasts = []
        for value in choices:
            if value == values[key]:
                continue
            moved = estimate({**values, key: value})
            contrasts.append({'to': value, **{k+'_delta': moved[k]-current[k] for k in OUTPUT_KEYS}})
        sensitivity.append({'key': key, 'value': values[key], 'unit': spec['unit'],
                            'kind': 'discrete_contrasts', 'contrasts': contrasts,
                            'goal_recommendation': False})
    payload = {'schema': 'longevity-levers/1', 'model': manifest['name'],
               'model_zh': TITLE, 'current': current, 'sensitivity': sensitivity,
               'levers': [], 'note_zh': TARGET_NOTE,
               'fixed': {k: values[k] for k in ('age', 'sex', 'race_code', 'eligible')}}
    if targets:
        payload['targets'] = estimate({**values, **targets})
        for key, value in targets.items():
            moved = estimate({**values, key: value})
            spec = next(s for s in manifest['inputs'] if s['key'] == key)
            payload['levers'].append({'key': key, 'from': values[key], 'to': value,
                                      'unit': spec['unit'], **moved,
                                      **{k+'_delta': moved[k]-current[k] for k in OUTPUT_KEYS}})
    return payload


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    for flag in ('measurements', 'age', 'sex', 'eligible', 'targets'):
        parser.add_argument('--'+flag)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('report.md', 'result.json', 'levers.json', 'problems.json'):
        (args.out/name).unlink(missing_ok=True)
    collected = collect(args.measurements, manifest)
    values, problems = dict(collected.values), list(collected.problems)
    if collected.unmatched:
        problems.append(problem('measurements', '存在无法识别的问卷项目：'+', '.join(collected.unmatched), 'unknown'))
    for key in ('age', 'eligible'):
        value = scalar(manifest, key, getattr(args, key), problems)
        if value is not None:
            values[key] = value
    codes = {'female':0, 'f':0, '女':0, '0':0, 'male':1, 'm':1, '男':1, '1':1}
    sex = codes.get((args.sex or '').strip().lower())
    if sex is None:
        problems.append(problem('sex', '请明确提供模型性别 female/女/0 或 male/男/1。', 'missing' if args.sex is None else 'parse'))
    else:
        problems.extend(skillkit.check_scalar(manifest, 'sex', sex))
        values['sex'] = sex
    problems.extend(integers(values))
    if 'eligible' in values and values['eligible'] != 1:
        problems.append(problem('eligible', '须确认已诊断糖尿病、社区居住（非养老院或辅助生活机构）的美国 Medicare 老年受益人；未知或不符合时不计算。', 'scope'))
    targets = {}
    if args.targets:
        target_manifest = {**manifest, 'inputs': [dict(s, required=False) for s in manifest['inputs']
                                                if s['from'] == 'measurements' and s['key'] != 'race_code']}
        target_data = collect(args.targets, target_manifest)
        targets = dict(target_data.values)
        problems.extend(target_data.problems)
        problems.extend(integers(targets))
        if target_data.unmatched or not targets:
            problems.append(problem('targets', '目标文件只能包含问卷情景变量，不接受年龄、性别、族群、适用条件或未知项目；至少填写一项。', 'target'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text(encoding='utf-8').split('\n',1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        skillkit.write_result(args.out, manifest, {k: None for k in OUTPUT_KEYS})
        return skillkit.EXIT_INPUT_PROBLEM
    output = estimate(values)
    payload = levers(values, targets, manifest)
    skillkit.write_result(args.out, manifest, output)
    (args.out/'levers.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 本次计算', '',
             f"表5（三分类居家受限）模型估计 HbA1c：**{output[OUTPUT_KEYS[0]]:.2f}%**。",
             f"附录表8（二分类居家受限）模型估计 HbA1c：**{output[OUTPUT_KEYS[1]]:.2f}%**。",
             '两项是同一研究不同模型的条件均值估计，不是两次化验结果，也不是个人正常范围。',
             '暂定状态：尚无完整个人算例复现；使用印出的舍入系数，未提供个人预测区间或外部验证精度。',
             '研究来自美国社区老年糖尿病人群，未验证中国人群适用性；美国保险与食物券不能用本地项目自动替代。',
             '', '### 本次输入', '', '|项目|值|单位|', '|---|---:|---|']
    lines += [f"|{s['label_zh']}|{values[s['key']]:g}|{s['unit']}|" for s in manifest['inputs']]
    lines += ['', TARGET_NOTE]
    if targets:
        lines += ['', '### 指定的假设情景', '', '|模型|情景估计（%）|相对当前变化（百分点）|', '|---|---:|---:|']
        lines += [f"|表{t}|{payload['targets'][key]:.2f}|{payload['targets'][key]-output[key]:+.2f}|" for t,key in zip((5,8),OUTPUT_KEYS)]
        labels = {s['key']:s['label_zh'] for s in manifest['inputs']}
        lines += ['', '仅改变指定输入，其余保持当前值：']
        lines += [f"- {labels[k]}：{values[k]:g} → {value:g}" for k,value in targets.items()]
    lines += ['', f'边界: {BOUNDARY}']
    (args.out/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
