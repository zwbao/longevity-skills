"""Offline, categorical lookup of the original printed survival tables."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE_CUTS, AGE_LABELS, BOUNDARY, CATEGORY_PROBES, ETABLE_3,
                     OUTCOMES, OUTPUTS, SPEED_CUTS, SPEED_LABELS, TABLE_2, TITLE, WALK_METERS)


def lookup(age, sex, speed):
    a, g = bisect_right(AGE_CUTS, age), bisect_right(SPEED_CUTS, speed)
    col = a + (3 if sex == 'female' else 0)
    result = {'gait_speed_m_s': speed, 'gait_speed_group': SPEED_LABELS[g], 'age_group': AGE_LABELS[a]}
    for key, cell in zip(OUTCOMES, (TABLE_2[g][col], TABLE_2[g][col+6], ETABLE_3[g][col])):
        estimate, lower, upper = cell if cell is not None else (None,None,None)
        stem, suffix = key.rsplit('_',1)
        result.update({key:estimate, f'{stem}_lower_{suffix}':lower, f'{stem}_upper_{suffix}':upper})
    return result


def problem(key, message, kind='unsupported'):
    return skillkit.Problem(key,key,kind,message)


def collect(path, manifest):
    try:
        data = skillkit.collect_file(path,manifest)
    except (OSError,ValueError,UnicodeError) as exc:
        return {}, [problem('measurements',f'无法读取测量文件：{exc}','file')]
    errors = list(data.problems)
    if data.unmatched:
        errors.append(problem('measurements','无法识别的输入：'+'、'.join(data.unmatched),'unknown'))
    return data.values, errors


def differences(current, other):
    return {k: None if current[k] is None or other[k] is None else round(other[k]-current[k],10) for k in OUTCOMES}


def levers(age, sex, time, targets, manifest):
    current = lookup(age,sex,WALK_METERS/time)
    neighbors = []
    for probe in CATEGORY_PROBES:
        other = lookup(age,sex,probe)
        neighbors.append({'value': WALK_METERS/probe, 'unit':'s', 'gait_speed_group':other['gait_speed_group'],
                          'outputs':other, 'delta':differences(current,other)})
    data = {'schema':'longevity-levers/1','model':manifest['name'],'model_zh':TITLE,
            'current':current,
            'note_zh':'仅比较同年龄性别人群的已印出步速档；示例用时是各档代表点，不是建议目标。没有连续导数；生存率差为百分点，中位生存期差为年，缺值保留null。差异不代表改变步速后的因果获益。',
            'sensitivity':[
                {'key':'four_meter_walk_time_s','label_zh':'四米步行用时','unit':'s','value':time,
                 'method':'printed_category_difference','neighbors':neighbors},
                {'key':'age','label_zh':'年龄','unit':'a','value':age,'method':'not_modifiable','neighbors':[]},
                {'key':'sex','label_zh':'论文性别分组','value':sex,'method':'not_modifiable','neighbors':[]},
            ], 'levers':[]}
    if targets:
        value = targets['four_meter_walk_time_s']
        other = lookup(age,sex,WALK_METERS/value)
        data['targets'] = {'values':targets,'outputs':other,'delta':differences(current,other)}
        data['levers'] = [{'key':'four_meter_walk_time_s','from':time,'to':value,'unit':'s',
                           'outputs':other,'delta':differences(current,other)}]
    return data


def format_cell(result,key):
    if result[key] is None:
        return 'NE（原表无法估计）'
    stem,suffix = key.rsplit('_',1)
    return f"{result[key]:g}（{result[f'{stem}_lower_{suffix}']:g}–{result[f'{stem}_upper_{suffix}']:g}）"


def render(age,sex,time,result,scenario):
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的查表结果', '',
             f'年龄：{age:g}岁（表中{result["age_group"]}岁组）；性别：{"男性" if sex == "male" else "女性"}。',
             f'静止起步、平常速度走4米用时：{time:g}秒；步速：{result["gait_speed_m_s"]:.4g} m/s，匹配{result["gait_speed_group"]} m/s组。', '',
             '| 同组人群估计 | 表值（95%置信区间） | 来源 |','|---|---:|---|']
    for key,(label,unit,source) in OUTCOMES.items():
        lines.append(f'| {label}（{"年" if unit == "a" else "%"}） | {format_cell(result,key)} | {source} |')
    lines += ['', '中位剩余生存期是同组生存曲线降至一半时对应的年数，不是平均寿命或你的剩余寿命。置信区间描述人群估计的不确定性，不是个人寿命范围。',
              '生存率的NE表示该单元格人数不足；中位生存期的NE表示随访结束时死亡尚未达到一半。不能把NE当作零、无限寿命或邻近档的值。',
              '这些是不同队列估计合并后的原始表值；部分档位不单调，生存率与中位数不能相互推导，未做平滑或插值。',
              '适用背景为65岁及以上、社区居住、能完成平常步速测量的老年人；多数参与者为白人，没有针对中国人群或当前年代重新校准。不能用跑步、最快步速、手环全天平均速度或其他距离的用时替代。']
    if 'targets' in scenario:
        lines += ['', '## 你指定的用时情景', '',
                  f'目标用时：{scenario["targets"]["values"]["four_meter_walk_time_s"]:g}秒；仅改变查表分组，年龄和性别固定。',
                  '以下差异不代表加快步速能带来的延寿效果。']
        other = scenario['targets']['outputs']
        for key,(label,unit,_) in OUTCOMES.items():
            delta = scenario['targets']['delta'][key]
            diff = '无法计算（存在NE）' if delta is None else f'{delta:+g}{"年" if unit == "a" else "个百分点"}'
            lines.append(f'- {label}：{format_cell(other,key)}；与当前表值差：{diff}。')
    lines += ['',f'边界: {BOUNDARY}','']
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements',type=Path)
    parser.add_argument('--targets',type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--out',type=Path,default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True,exist_ok=True)
    for name in ('result.json','problems.json','report.md','levers.json'):
        (args.out/name).unlink(missing_ok=True)
    values,errors = collect(args.measurements,manifest)
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        errors += skillkit.check_scalar(manifest,'age',age)
    except ValueError:
        errors.append(problem('age','年龄必须是有限数字。','parse'))
    if args.sex not in ('male','female'):
        errors.append(problem('sex','请提供论文性别分组male（男性）或female（女性）。','missing' if args.sex is None else 'parse'))
    targets = {}
    if args.targets is not None:
        targets,target_errors = collect(args.targets,manifest)
        for p in target_errors: p.message_zh = '目标文件：'+p.message_zh
        errors += target_errors
    if errors:
        report = skillkit.write_problems(args.out,errors,TITLE,BOUNDARY)
        body = report.read_text().split('\n',1)[1]
        report.write_text('\n'.join([f'# {TITLE}','',*paper_card_lines(),'',body]),encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    time = values['four_meter_walk_time_s']
    result = lookup(age,args.sex,WALK_METERS/time)
    scenario = levers(age,args.sex,time,targets,manifest)
    skillkit.write_result(args.out,manifest,result)
    (args.out/'levers.json').write_text(json.dumps(scenario,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    (args.out/'report.md').write_text(render(age,args.sex,time,result,scenario),encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
