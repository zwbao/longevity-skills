"""Relative Cox hazards between two explicitly supplied CHARGE-AF trajectories."""
import argparse
import json
import math
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import HR

TITLE = '历次 CHARGE-AF 评分的房颤相对危险度'
BOUNDARY = ('预印本，未经同行评审；这是美国 ARIC 人群观察关联的模型换算，'
            '不是个人绝对发病概率、诊断或改变评分后的治疗收益；'
            '不适用于已确诊房颤者，不用于决定筛查频率，不能据此开始、停用或调整药物。')


def contrast(deltas, analysis, sex, model):
    return math.exp(sum(math.log(hr) * deltas[v]
                        for v, hr in zip(range(4, 4-model, -1), HR[analysis, sex][model-1])))


def evaluate(values, analysis='primary', sex='pooled', model=1):
    deltas = {v: values[f'visit{v}_pct'] - values[f'reference_visit{v}_pct']
              for v in range(4, 4-model, -1)}
    ratio = contrast(deltas, analysis, sex, model)
    return {'relative_hazard': ratio, 'log_relative_hazard': math.log(ratio),
            'model': model, 'analysis': analysis, 'stratum': sex}


def problem(key, kind, message):
    return skillkit.Problem(key, key, kind, message)


def collect(path, manifest, model, target=False):
    try:
        data = skillkit.collect_file(path, manifest)
    except (OSError, ValueError, TypeError) as exc:
        return {}, [problem('targets' if target else 'measurements', 'file', f'无法读取表格：{exc}')]
    problems = [p for p in data.problems if not (target and p.kind == 'missing')]
    if data.unmatched:
        problems.append(problem('measurements', 'unknown', '无法识别项目：' + '、'.join(data.unmatched)))
    if target:
        for key in data.values:
            if key != 'visit4_pct':
                problems.append(problem(key, 'target', '目标情景只接受最新个人评分；历史评分与参照不能作为可改变目标。'))
        if not data.values and not problems:
            problems.append(problem('visit4_pct', 'missing', '目标表缺少最新个人评分。'))
    else:
        for v in range(4, 4-model, -1):
            for prefix in ('', 'reference_'):
                key = f'{prefix}visit{v}_pct'
                if key not in data.values and not any(p.key == key for p in problems):
                    problems.append(problem(key, 'missing', f'模型 {model} 缺少 {key}；不能以零或其他访视代替。'))
    return data.values, problems


def make_levers(values, targets, manifest, analysis, sex, model):
    current = evaluate(values, analysis, sex, model)
    specs = {s['key']: s for s in manifest['inputs']}
    sensitivity = []
    for v, hr in zip(range(4, 4-model, -1), HR[analysis, sex][model-1]):
        for prefix, sign in (('', 1), ('reference_', -1)):
            key = f'{prefix}visit{v}_pct'
            sensitivity.append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': '%',
                'value': values[key], 'hr_per_percentage_point': sign * current['relative_hazard'] * math.log(hr),
                'modifiable': key == 'visit4_pct'})
    result = {'schema': 'longevity-levers/1', 'model': manifest['name'], 'model_zh': TITLE,
              'current': current, 'sensitivity': sensitivity, 'levers': [],
              'note_zh': '敏感度是局部数学导数。评分含年龄等不可改变因素；目标只是代入情景，不代表可达到或干预效果。' + BOUNDARY}
    if targets:
        outputs = evaluate(dict(values, **targets), analysis, sex, model)
        result['targets'] = {'values': targets, 'outputs': outputs}
        for key, value in targets.items():
            moved = evaluate(dict(values, **{key: value}), analysis, sex, model)
            result['levers'].append({'key': key, 'label_zh': specs[key]['label_zh'], 'unit': '%',
                'from': values[key], 'to': value, 'outputs': moved,
                'change': {'relative_hazard': moved['relative_hazard'] - current['relative_hazard']}})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--targets', type=Path)
    parser.add_argument('--model', default='1')
    parser.add_argument('--analysis', default='primary')
    parser.add_argument('--sex', default='pooled')
    parser.add_argument('--age')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('result.json', 'levers.json', 'problems.json', 'report.md'):
        (args.out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    problems = []
    model = int(args.model) if args.model in ('1', '2', '3', '4') else 1
    if args.model not in ('1', '2', '3', '4'):
        problems.append(problem('model', 'choice', '模型须为 1、2、3 或 4。'))
    if (args.analysis, args.sex) not in HR:
        problems.append(problem('analysis', 'choice', '主分析 primary 可选 pooled/male/female；五年分析 secondary 仅支持 pooled。'))
    values, issues = collect(args.measurements, manifest, model)
    problems += issues
    age = None
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, 'age', age)
        except ValueError:
            problems.append(problem('age', 'parse', '年龄须为有限数字。'))
    targets = {}
    if args.targets is not None:
        targets, issues = collect(args.targets, manifest, model, target=True)
        problems += issues
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        body = path.read_text().split('\n', 1)[1]
        path.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM

    outputs = evaluate(values, args.analysis, args.sex, model)
    levers = make_levers(values, targets, manifest, args.analysis, args.sex, model)
    analysis_label = '完整随访主分析' if args.analysis == 'primary' else '随访限制为五年的次要分析'
    sex_label = {'pooled': '总体', 'male': '男性', 'female': '女性'}[args.sex]
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f'模型 {model}；{analysis_label}；{sex_label}。',
             f'相对于你明确提供的参照评分轨迹，模型危险比为 **{outputs["relative_hazard"]:.4g}**。',
             '分子是个人轨迹，分母是参照轨迹；1 表示模型危险度相同。危险比不是概率比，也不是发病概率百分数。', '',
             '| 访视 | 个人评分（%） | 参照评分（%） | 差（百分点） |',
             '| --- | ---: | ---: | ---: |']
    for v in range(4, 4-model, -1):
        x, ref = values[f'visit{v}_pct'], values[f'reference_visit{v}_pct']
        lines.append(f'| {v} | {x:g} | {ref:g} | {x-ref:g} |')
    unused = sorted(k for k in values if k not in {s['key'] for s in levers['sensitivity']})
    if unused:
        lines += ['', '所选模型未使用：' + '、'.join(unused) + '。']
    if age is not None:
        lines += ['', f'最近访视年龄：{age:g} 岁（仅作为上下文，不额外进入方程）。']
    lines += ['', '访视 4 为最新一次；访视 3、2、1 约分别在其前三年、六年、九年。任意短间隔重复评分不能视为已经验证。',
              '研究来自美国中老年人群，入组时为 45–64 岁，分析基线约九年后；中国人群和其他年龄段的个人预测效度未验证。',
              '0–100% 是输入的数学范围，不是论文验证的范围；远离研究常见评分时属于外推。',
              '系数按论文四舍五入值计算；没有联合模型基线生存函数或系数协方差，因此不输出绝对风险或联合置信区间。',
              '不同模型、不同性别的危险比具有各自的参照，不能互相比大小来推断绝对风险。']
    if targets:
        lines += ['', '## 目标情景', '',
                  f'只将最新个人评分替换为 {targets["visit4_pct"]:g}%，历史和参照固定，模型危险比变为 {levers["targets"]["outputs"]["relative_hazard"]:.4g}。',
                  '这是你指定的数学情景；评分包含年龄等因素，不能将该变化解释为实际干预收益。']
    lines += ['', f'边界：{BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, outputs)
    (args.out / 'levers.json').write_text(json.dumps(levers, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
