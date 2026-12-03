#!/usr/bin/env python3
"""Evaluate only the explicitly printed Figure 1c weighted sum (draft)."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import skillkit
from paper_card import lines as paper_card_lines
from presets import WEIGHTS, TIMED_DISTANCE_M, TARGET_KEYS, BOUNDARY

TITLE = 'FMI图示公式个人报告（仍在验证）'


def terms(values):
    v = dict(values)
    v['walking_speed'] = sum(TIMED_DISTANCE_M/v[k] for k in ('walk_trial1_s','walk_trial2_s'))/2
    return {k: weight*v[k] for k,weight in WEIGHTS.items()}


def score(values):
    return sum(terms(values).values())


def categorical_problems(values):
    out=[]
    for key in ('current_smoking','cci_score','chair_stands_30s','hospital_stay_d'):
        if key in values and not values[key].is_integer():
            out.append(skillkit.Problem(key,key,'integer','该项目必须是整数；当前吸烟仅接受0或1。'))
    return out


def collect(path, manifest):
    try:
        return skillkit.collect_file(path,manifest)
    except (OSError,ValueError,TypeError) as e:
        return skillkit.Collected(problems=[skillkit.Problem('measurements','输入表','file',f'无法读取输入表：{e}')])


def levers(values, targets, manifest):
    current=score(values)
    specs={s['key']:s for s in manifest['inputs']}
    sensitivities=[]
    for key in sorted(TARGET_KEYS):
        slope = (-WEIGHTS['walking_speed']*TIMED_DISTANCE_M/(2*values[key]**2)
                 if key.startswith('walk_trial') else WEIGHTS[key])
        sensitivities.append(dict(key=key,label_zh=specs[key]['label_zh'],
            unit=specs[key]['unit'],value=values[key],score_per_unit=slope))
    result=dict(schema='longevity-levers/1',model='fmi_figure1c_sum',
        model_zh='FMI图1c原式加权和（尚未复现）',current={'fmi_formula_sum':current},
        sensitivity=sensitivities,levers=[],note_zh=BOUNDARY)
    for key,target in targets.items():
        moved=score({**values,key:target})
        result['levers'].append(dict(key=key,label_zh=specs[key]['label_zh'],
            unit=specs[key]['unit'],**{'from':values[key]},to=target,
            fmi_formula_sum=moved,fmi_formula_sum_delta=moved-current))
    if targets:
        moved=score({**values,**targets})
        result['targets']=dict(values=targets,fmi_formula_sum=moved,fmi_formula_sum_delta=moved-current)
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements',type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--hospital-window',default='')
    parser.add_argument('--targets',type=Path)
    parser.add_argument('--out',type=Path,default=Path('out'))
    args=parser.parse_args(argv)
    manifest=skillkit.load_manifest(__file__)
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    for name in ('report.md','result.json','problems.json','levers.json'):
        (out/name).unlink(missing_ok=True)
    collected=collect(args.measurements,manifest)
    values=collected.values
    problems=list(collected.problems)+categorical_problems(values)
    try:
        age=None if args.age is None else skillkit.parse_number(args.age)
        problems+=skillkit.check_scalar(manifest,'age',age)
        if age is not None:values['age']=age
    except ValueError:
        problems.append(skillkit.Problem('age','实足年龄','parse','年龄必须是有限数值，单位为岁。'))
    sex={'female':'female','女':'female','f':'female','male':'male','男':'male','m':'male'}.get((args.sex or '').lower())
    if sex is None:
        problems.append(skillkit.Problem('sex','性别','missing','请提供--sex female（女）或male（男），用于适用人群提示。'))
    if not args.hospital_window.strip():
        problems.append(skillkit.Problem('hospital_window','住院史窗口与来源','missing',
            '请用--hospital-window注明基线前住院天数的统计窗口和来源；论文未交代窗口，不能默认为过去一年。'))
    targets={}
    if args.targets is not None:
        target_manifest={**manifest,'inputs':[{**s,'required':False} for s in manifest['inputs']]}
        c=collect(args.targets,target_manifest)
        problems+=c.problems+categorical_problems(c.values)
        problems += [skillkit.Problem(k,k,'target','目标表包含未识别项目。') for k in c.unmatched]
        problems += [skillkit.Problem(k,k,'target','历史住院天数和合并症指数不能作为可改变目标。') for k in c.values if k not in TARGET_KEYS]
        if not c.values and not c.problems and not c.unmatched:
            problems.append(skillkit.Problem('targets','目标表','missing','目标表没有可用项目。'))
        targets=c.values
    if problems:
        report=skillkit.write_problems(out,problems,TITLE,BOUNDARY)
        text=report.read_text()
        report.write_text('\n'.join([f'# {TITLE}','',*paper_card_lines(),'','\n'.join(text.splitlines()[2:])])+'\n')
        skillkit.write_result(out,manifest,{'fmi_formula_sum':None})
        return skillkit.EXIT_INPUT_PROBLEM
    total=score(values)
    text=[f'# {TITLE}','',*paper_card_lines(),'', '## 你的结果','',
        f'图1c原式加权和：**{total:.4f}**。尚未复现论文的个人FMI数值。',
        '这个数没有已核对的个人参考区间，不能按正负、大小或论文四分位给你标注衰弱程度。',
        f'住院史输入的统计窗口与来源：{args.hospital_window.strip()}。',
        '原文未交代住院史回溯窗口，此输入的研究可比性仍不确定。']
    if sex!='female' or not 75<=values['age']<=80:
        text += ['','适用性：超出推导人群（75–80岁瑞典社区居住女性），只展示公式算术结果。']
    text += ['','## 输入与逐项贡献','', '| 项目 | 输入 | 原式贡献 |','|---|---:|---:|']
    specs={s['key']:s for s in manifest['inputs']}
    for key,contribution in terms(values).items():
        if key=='walking_speed':
            label='两次6米计时换算后的平均步速'
            value=sum(TIMED_DISTANCE_M/values[k] for k in ('walk_trial1_s','walk_trial2_s'))/2
            unit='m/s'
        else:
            label=specs[key]['label_zh'];value=values[key];unit=specs[key]['unit']
        text.append(f'| {label} | {value:g} {unit} | {contribution:.4f} |')
    payload=levers(values,targets,manifest)
    if targets:
        text += ['','## 你指定的目标情景','',
            f"所有目标同时代入的加权和：{payload['targets']['fmi_formula_sum']:.4f}；变化：{payload['targets']['fmi_formula_sum_delta']:+.4f}。",
            '这是数学代入，不是目标建议或治疗效果预测。住院史和疾病史保持不变。']
    if collected.unmatched:
        text += ['', '未进入公式的其他项目：'+'、'.join(collected.unmatched)+'。']
    text += ['', '边界：'+BOUNDARY]
    (out/'report.md').write_text('\n'.join(text)+'\n')
    skillkit.write_result(out,manifest,{'fmi_formula_sum':total})
    (out/'levers.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
