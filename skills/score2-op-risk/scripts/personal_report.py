#!/usr/bin/env python3
"""SCORE2-OP 10-year primary endpoint; published calibration remains draft."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (TITLE, BOUNDARY, DRAFT_NOTE, LEVER_NOTE, MEASUREMENTS, MODIFIABLE,
                     CENTRES, COEFFICIENTS, BASE_SURVIVAL_10Y, MEAN_LP, SCALES,
                     COUNTRIES, COUNTRY_ALIASES, REGION_ZH)


def compute(values, age, sex, region):
    """Methods Tables 1–3; stable algebra avoids log(1 - rounded risk)."""
    b = COEFFICIENTS[sex]
    a = age - CENTRES['age']
    lp = b['age'] * a
    for key in ('diabetes', 'current_smoking', 'sbp_mmhg', 'tc_mmol_l', 'hdl_mmol_l'):
        x = values[key] - CENTRES.get(key, 0)
        lp += (b[key] + b['age_' + key] * a) * x
    log_hazard = math.log(-math.log(BASE_SURVIVAL_10Y[sex])) + lp - MEAN_LP[sex]
    original = -math.expm1(-math.exp(log_hazard))
    scale1, scale2 = SCALES[region][sex]
    risk = -math.expm1(-math.exp(scale1 + scale2 * log_hazard))
    return {'risk_10y_pct': 100 * risk, 'original_risk_10y_pct': 100 * original,
            'linear_predictor': lp, 'risk_region': region, 'validation_status': 'draft'}


def problem(key, message, kind='value'):
    return skillkit.Problem(key, key, kind, message)


def read_file(path, manifest):
    try:
        return skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return skillkit.Collected(problems=[problem('file', f'无法读取输入表：{exc}', 'file')])


def relationship_problems(values):
    problems = []
    for key in ('current_smoking', 'diabetes', 'prior_cvd'):
        if key in values and values[key] not in (0, 1):
            problems.append(problem(key, f'{key} 仅接受0或1，不能用小数表示未知或概率。'))
    if values.get('prior_cvd') == 1:
        problems.append(problem('prior_cvd', '已有冠心病、卒中或外周动脉病，不属于本模型的首次事件预测人群。', 'population'))
    if 'tc_mmol_l' in values and 'hdl_mmol_l' in values and values['hdl_mmol_l'] >= values['tc_mmol_l']:
        problems.append(problem('hdl_mmol_l', 'HDL胆固醇必须小于总胆固醇，请核对数值、项目和单位。'))
    return problems


def resolve_country(raw):
    name = (raw or '').strip().casefold()
    name = COUNTRY_ALIASES.get(name, name).casefold()
    for region, countries in COUNTRIES.items():
        for country in countries:
            if country.casefold() == name:
                return country, region
    return None, None


def levers(values, age, sex, region, targets, manifest):
    current = compute(values, age, sex, region)['risk_10y_pct']
    sensitivity = []
    for key in MODIFIABLE:
        spec = skillkit.spec_by_key(manifest, key)
        item = {'key': key, 'label_zh': spec['label_zh'], 'unit': spec['unit'], 'value': values[key]}
        if key == 'current_smoking':
            alt = 1 - values[key]
            item.update(alternative=alt, risk_delta_pp=compute(dict(values, **{key: alt}), age, sex, region)['risk_10y_pct'] - current,
                        kind='binary_difference')
        else:
            # Exact derivative in percentage points per input unit.
            b = COEFFICIENTS[sex]
            beta = b[key] + b['age_' + key] * (age - CENTRES['age'])
            p = current / 100
            hazard = -math.log1p(-p)
            item.update(per_unit=100 * (1 - p) * hazard * SCALES[region][sex][1] * beta,
                        kind='derivative', slope_unit='percentage_points_per_unit')
        sensitivity.append(item)
    result = {'schema': 'longevity-levers/1', 'model': 'score2-op-risk', 'model_zh': TITLE,
              'validation_status': 'draft', 'current': {'risk_10y_pct': current, 'risk_region': region},
              'sensitivity': sensitivity, 'levers': [], 'note_zh': LEVER_NOTE + DRAFT_NOTE}
    for key, target in targets.items():
        risk = compute(dict(values, **{key: target}), age, sex, region)['risk_10y_pct']
        spec = skillkit.spec_by_key(manifest, key)
        result['levers'].append({'key': key, 'label_zh': spec['label_zh'], 'unit': spec['unit'],
                                 'from': values[key], 'to': target, 'risk_10y_pct': risk,
                                 'risk_delta_pp': risk - current})
    if targets:
        risk = compute(dict(values, **targets), age, sex, region)['risk_10y_pct']
        result['targets'] = {'values': targets, 'risk_10y_pct': risk, 'risk_delta_pp': risk - current}
    return result


def with_card(text):
    title, _, rest = text.partition('\n')
    return '\n'.join([title, '', *paper_card_lines(), '', rest.lstrip('\n')])


def run(args):
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    # A failed rerun must not expose prior successful predictions.
    for name in ('problems.json', 'result.json', 'levers.json', 'report.md'):
        (out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    collected = read_file(args.measurements, manifest)
    values = collected.values
    problems = list(collected.problems)
    age = None
    if args.age is not None:
        try:
            age = float(args.age)
        except (ValueError, TypeError):
            problems.append(problem('age', '年龄需要以岁填写一个数值。', 'parse'))
    problems += skillkit.check_scalar(manifest, 'age', age)
    sex = {'male': 'male', 'm': 'male', '男': 'male',
           'female': 'female', 'f': 'female', '女': 'female'}.get((args.sex or '').strip().casefold())
    if sex is None:
        problems.append(problem('sex', '请提供模型性别分层：male/男 或 female/女。', 'missing' if args.sex is None else 'value'))
    country, region = resolve_country(args.country)
    if country is None:
        problems.append(problem('country', '请提供补充表S2内的居住国家；中国等未列出的国家没有本论文校准参数，不能默认分配地区。',
                                'missing' if args.country is None else 'population'))
    problems += relationship_problems(values)
    targets = {}
    if args.targets is not None:
        target_manifest = dict(manifest, inputs=[dict(s, required=False) for s in manifest['inputs'] if s['key'] in MODIFIABLE])
        target_collected = read_file(args.targets, target_manifest)
        targets = target_collected.values
        problems += target_collected.problems
        for name in target_collected.unmatched:
            problems.append(problem('targets', f'目标表中的「{name}」不支持；仅可替换收缩压、总胆固醇、HDL胆固醇、当前吸烟。'))
        if not targets and not target_collected.problems:
            problems.append(problem('targets', '目标表没有有效目标值。', 'missing'))
        # Each isolated target and their combination must be physically consistent.
        for key, value in targets.items():
            problems += relationship_problems(dict(values, **{key: value}))
        problems += relationship_problems(dict(values, **targets))
    if problems:
        path = skillkit.write_problems(out, problems, TITLE, BOUNDARY)
        path.write_text(with_card(path.read_text(encoding='utf-8')), encoding='utf-8')
        skillkit.write_result(out, manifest, {s['key']: None for s in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    result = compute(values, age, sex, region)
    scenario = levers(values, age, sex, region, targets, manifest)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '', DRAFT_NOTE, '',
             f'居住国家：{country}；采用论文发表时的{REGION_ZH[region]}参数。',
             '地区名称表示人群校准组，不是你的个人风险等级；本文没有中国人群校准。', '',
             f'10 年首次心肌梗死、卒中或心血管死亡的复合风险（暂定）：**{result["risk_10y_pct"]:.1f}%**。',
             '模型已考虑非心血管死亡的竞争风险。不是单独的死亡概率，也不包括额外的心衰住院终点。', '',
             '## 使用的输入', '', f'年龄：{age:g} 岁；性别分层：{"男性" if sex == "male" else "女性"}。']
    for key, label, unit in MEASUREMENTS:
        shown = ('是' if values[key] == 1 else '否') if unit == '1' else f'{values[key]:g} {unit}'
        lines.append(f'- {label}：{shown}')
    if age >= 85:
        lines += ['', '高龄人群资料相对有限；本实现的年龄接受范围是部署限制，不表示每个年龄都经过充分验证。']
    if collected.unmatched:
        lines += ['', '未用于模型的额外项目：' + '、'.join(collected.unmatched) + '。']
    if targets:
        lines += ['', '## 目标值情景', '', LEVER_NOTE, '',
                  f'同时替换所给目标后的暂定风险：{scenario["targets"]["risk_10y_pct"]:.1f}%；'
                  f'与当前相比：{scenario["targets"]["risk_delta_pp"]:+.2f} 个百分点。']
        for item in scenario['levers']:
            lines.append(f'- 只替换{item["label_zh"]} {item["from"]:g} → {item["to"]:g} {item["unit"]}：'
                         f'变化 {item["risk_delta_pp"]:+.2f} 个百分点。')
    lines += ['', '校准前风险仅供公式核对，不应当作所在地的风险；详见 result.json。',
              '本报告不输出 5 年风险、个体置信区间或用药获益。近期治疗变化、衰弱和合并疾病需另行讨论。',
              '', f'边界: {BOUNDARY}', '']
    (out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    skillkit.write_result(out, manifest, result)
    (out / 'levers.json').write_text(json.dumps(scenario, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--country')
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    return run(parser.parse_args(argv))


if __name__ == '__main__':
    raise SystemExit(main())
