"""One-visit, age-block SOM projection of already standardized personal data."""
import argparse
import csv
import math
from pathlib import Path

import presets
import skillkit
from paper_card import lines as paper_card_lines

MANIFEST = skillkit.load_manifest(__file__)
TITLE = '个人代谢模式映射'
BOUNDARY = ('这是观察性人群研究的代谢模式相似性映射，不是诊断、个人疾病风险或生物年龄；'
            '不能据此开始或停止药物，也不能据此推断改变指标就能降低疾病风险。')


def merge_modules(values, band):
    return {f: math.fsum(values[presets.INPUT_KEYS[v]] * w
                        for v, w in presets.MODULES[f.split('.', 1)[1]])
            for f in presets.band_features(band)}


def match_profile(profile):
    # S1 p3: closest SOM prototype by least squares. No retraining or balancing.
    # Every prototype has the same complete feature coverage, so SSE gives the
    # same ordering as Numero's distance normalization on the observed columns.
    scored = [(math.fsum((value - float(p[k])) ** 2 for k, value in profile.items()), i)
              for i, p in enumerate(presets.PROTOTYPES)]
    distance, index = min(scored)  # exact ties resolve by printed worksheet order
    p = presets.PROTOTYPES[index]
    return {'subgroup': p['REGION'], 'district': p['DISTRICT'],
            'map_x': float(p['X']), 'map_y': float(p['Y']),
            'squared_distance': distance, 'n_features': len(profile)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex', help='采样时性别：female/male；上游标准化须使用该性别分层')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    # Avoid an old successful readout surviving a failed rerun.
    for name in ['result.json', 'problems.json']:
        (args.out/name).unlink(missing_ok=True)
    problems = []
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(MANIFEST, 'age', age)
    except (ValueError, TypeError):
        age = None
        problems.append(skillkit.Problem('age','采样年龄','invalid','采样年龄需要有限数值。'))
    if args.sex not in ['male','female']:
        problems.append(skillkit.Problem('sex','采样时性别','missing' if args.sex is None else 'invalid',
                                        '请提供采样时性别male或female，并核实上游标准化使用了相应分层。'))
    try:
        collected = skillkit.collect_file(args.measurements, MANIFEST)
        problems += collected.problems
        if collected.unmatched:
            problems.append(skillkit.Problem('measurements','测量项目','unknown',
                '无法识别的项目：'+', '.join(collected.unmatched)+'；需要标准化z分数对应的键名。'))
    except (OSError, ValueError, csv.Error) as exc:
        collected = skillkit.Collected()
        problems.append(skillkit.Problem('measurements','测量文件','invalid','测量文件无法读取：'+str(exc)))
    band = None
    if age is not None and 0 <= age <= 49:
        band = presets.age_band(age)
        labels = {s['key']:s['label_zh'] for s in MANIFEST['inputs']}
        for v in sorted(presets.required_variables(band)):
            key = presets.INPUT_KEYS[v]
            if key not in collected.values:
                problems.append(skillkit.Problem(key,labels[key],'missing',f'缺少{labels[key]}；不能用0或原始浓度补齐。'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        text = path.read_text(encoding='utf-8')
        path.write_text('\n'.join(paper_card_lines())+'\n\n'+text, encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    profile = merge_modules(collected.values, band)
    result = match_profile(profile)
    result['age_band'] = band
    skillkit.write_result(args.out, MANIFEST, result)
    lines = paper_card_lines() + ['', '# '+TITLE, '',
        f"你的分组：{presets.GROUP_ZH[result['subgroup']]}（{result['subgroup']}）。",
        f"采样年龄：{age:g}岁；年龄块：{band}；最近地图区域：{result['district']}。",
        f"本次使用{len(profile)}个合并后的维度；与原型的平方差和为{result['squared_distance']:.6g}。",
        '', '该组名描述的是与研究原型的相似性，不表示你符合相应疾病的诊断标准。距离没有公开的个人临床阈值。',
        '输入必须已经按队列、采样年龄和性别分批处理，包括适用时的对数转换。脚本不从单人的测量或参考区间推算z分数。',
        '这次只使用一次采样对应的年龄块。其他年龄块未参与，也未被补成0；不能把结果当作完整的终生轨迹分型。',
        '验证状态：仍在验证。未找到论文印出的个人输入到最终分组的独立算例。英国和芬兰队列的模式不能直接当作其他人群的风险校准。']
    if band == 'a':
        lines += ['本次采样小于3岁；论文发现稳定分层在儿童期逐渐形成，此次映射不能解释为稳定的成年代谢模式。']
    lines += ['', '边界：'+BOUNDARY]
    (args.out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
