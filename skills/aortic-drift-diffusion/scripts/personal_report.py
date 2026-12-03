#!/usr/bin/env python3
"""Offline evaluation of published aortic drift-diffusion reference models."""
import argparse
import csv
import math
from pathlib import Path
from statistics import NormalDist

import skillkit
from paper_card import lines as paper_card_lines
from presets import (AGE_CUTOFF, BOUNDARY, PARAMETERS, SEX_CODES,
                     SIGNIFICANCE, TITLE)


def thresholds(tail=SIGNIFICANCE):
    """Exact chi-square upper-tail cutoffs for df=1 and df=2 (Section II.E)."""
    return NormalDist().inv_cdf(1 - tail / 2)**2, -2 * math.log(tail)


def moments(age, key):
    x0, t0, beta, alpha = PARAMETERS[key]
    variance = 2 * alpha * (age - t0)
    if variance <= 0:
        raise ValueError('年龄使参考模型方差非正，不能计算。')
    return x0 + beta * (age - t0), math.sqrt(variance)


def evaluate(area, shape, age, sex):
    regime = 'child' if age < AGE_CUTOFF else 'adult'
    ma, sa = moments(age, f'{sex}_{regime}')
    mk, sk = moments(age, 'shape')
    za, zk = (area - ma) / sa, (shape - mk) / sk
    d2 = za * za + zk * zk
    one, two = thresholds()
    z95 = math.sqrt(one)
    return {
        'area_mean_ratio': ma, 'area_sd_ratio': sa,
        'area_lower_95_ratio': ma - z95 * sa, 'area_upper_95_ratio': ma + z95 * sa,
        'shape_mean_ratio': mk, 'shape_sd_ratio': sk,
        'shape_lower_95_ratio': mk - z95 * sk, 'shape_upper_95_ratio': mk + z95 * sk,
        'area_z': za, 'shape_z': zk,
        'area_outlier': 'outside' if za * za > one else 'inside',
        'shape_outlier': 'outside' if zk * zk > one else 'inside',
        'mahalanobis_squared': d2,
        'reference_tail_probability': math.exp(-d2 / 2),
        'joint_threshold_squared': two,
        'joint_outlier': 'outside' if d2 > two else 'inside',
        'size_regime': regime,
    }


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path, help='marker,value,unit CSV/TSV；两项作者流程归一化指标')
    parser.add_argument('--age', help='扫描时年龄（岁），4–99')
    parser.add_argument('--sex', help='female/f/女 或 male/m/男，模型性别分层')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('report.md', 'result.json', 'problems.json'):
        (args.out / filename).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError, csv.Error, AttributeError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            'measurements', '影像指标文件', 'file',
            f'无法读取测量文件：{exc}。请提供 marker,value,unit 格式的 CSV 或 TSV。')])
    problems = list(collected.problems)
    for name in collected.unmatched:
        problems.append(skillkit.Problem(name, name, 'unknown',
            f'无法识别指标「{name}」。需要作者流程的归一化表面积和积分高斯曲率波动；直径和原始曲率不能替代。'))
    age = None
    try:
        age = skillkit.parse_number(args.age) if args.age is not None else None
        problems += skillkit.check_scalar(manifest, 'age', age)
    except ValueError:
        problems.append(skillkit.Problem('age', '扫描时年龄', 'parse', '扫描时年龄必须是有限的岁数。'))
    sex = SEX_CODES.get(args.sex.strip().lower()) if args.sex is not None else None
    if sex is None:
        problems.append(skillkit.Problem('sex', '模型性别分层',
            'missing' if args.sex is None else 'category',
            '请提供 female/f/女 或 male/m/男；缺失或不属于论文二分层时无法选择模型，不作推断。'))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        heading, body = path.read_text(encoding='utf-8').split('\n', 1)
        path.write_text(heading + '\n\n' + '\n'.join(paper_card_lines()) + '\n' + body,
                        encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM

    r = evaluate(collected.values['aortic_area_ratio'],
                 collected.values['aortic_curvature_ratio'], age, sex)
    states = {'inside': '位于参考范围内', 'outside': '超出参考范围'}
    report = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
        f'扫描时年龄：{age:g} 岁；性别分层：{"女" if sex == "female" else "男"}；'
        f'大小模型：{"儿童" if r["size_regime"] == "child" else "成人"}。', '',
        '| 指标（无量纲） | 你的值 | 同龄参考均值 | 参考人群中央 95% 区间 | z 值 |',
        '| --- | ---: | ---: | ---: | ---: |',
        f'| 归一化表面积 | {collected.values["aortic_area_ratio"]:.4f} | {r["area_mean_ratio"]:.4f} | '
        f'{r["area_lower_95_ratio"]:.4f}–{r["area_upper_95_ratio"]:.4f} | {r["area_z"]:+.3f} |',
        f'| 归一化积分高斯曲率波动 | {collected.values["aortic_curvature_ratio"]:.4f} | '
        f'{r["shape_mean_ratio"]:.4f} | {r["shape_lower_95_ratio"]:.4f}–{r["shape_upper_95_ratio"]:.4f} | '
        f'{r["shape_z"]:+.3f} |', '',
        f'联合偏离值 d²：**{r["mahalanobis_squared"]:.4f}**；'
        f'参考阈值：{r["joint_threshold_squared"]:.4f}；**{states[r["joint_outlier"]]}**。', '',
        f'参考分布尾概率：{r["reference_tail_probability"]:.4g}。'
        '它表示在模型参考分布下出现同等或更大联合偏离的概率，不是患病概率。', '',
        f'单项比较：表面积{states[r["area_outlier"]]}；曲率波动{states[r["shape_outlier"]]}。'
        '单项和联合阈值不同，不能只凭某一项是否越界推断联合结果。', '',
        'z 值为正表示高于参考均值，为负表示低于参考均值；联合距离不区分偏离方向。'
        '区间描述参考人群的分布，不是你的测量误差，也不是个人未来轨迹。', '',
        '## 适用范围与验证', '',
        '预印本，未经同行评审；这是暂定研究读出。已复现文中印出的卡方阈值，'
        '尚未复现完整的个人输入—输出示例。使用作者公开笔记本保存的完整精度参数，未重新拟合。', '',
        '输入须来自与作者一致的胸主动脉分割与尺度空间处理，分割范围从右冠状动脉至腹腔干。'
        '两个归一化值必须与作者参考尺度一致；原始表面积、直径、局部曲率或任意软件的归一化数值不能替代。'
        '本报告不直接处理 CTA、DICOM 或网格文件。', '',
        '参考模型主要来自美国单中心创伤人群，未按心血管危险因素筛除；'
        '中国人群及其他主动脉疾病的适用性尚未验证。范围内不能排除疾病，范围外也不能确诊夹层。', '',
        f'边界：{BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(report), encoding='utf-8')
    skillkit.write_result(args.out, manifest, r)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
