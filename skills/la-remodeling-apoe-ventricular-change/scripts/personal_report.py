#!/usr/bin/env python3
"""Retrospective LA trajectory contrast; no model fitting or network access."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import LA_MEAN, LA_SD, NONCARRIER, INTERACTION, SLOPE_CI, TITLE, BOUNDARY


def group_slope(carrier, noncarrier=NONCARRIER, interaction=INTERACTION):
    return noncarrier + carrier * interaction


def ols_slope(dimensions, times):
    tx, dy = sum(times) / len(times), sum(dimensions) / len(dimensions)
    return sum((t - tx) * (d - dy) for t, d in zip(times, dimensions)) / sum((t - tx) ** 2 for t in times)


def contrast_for_rate(rate, carrier):
    z = (rate - LA_MEAN) / LA_SD
    low, high = sorted(c * z for c in SLOPE_CI[carrier])
    return {'la_slope_cm_per_year': rate, 'la_slope_z': z,
            'annual_contrast_sd_per_year': group_slope(carrier) * z,
            'annual_contrast_ci_low': low, 'annual_contrast_ci_high': high}


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age')
    parser.add_argument('--sex')
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args(argv)
    manifest = skillkit.load_manifest(__file__)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename in ('result.json', 'problems.json', 'report.md'):
        (args.out / filename).unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
        values, problems = collected.values, list(collected.problems)
    except (OSError, ValueError, UnicodeError) as exc:
        values = {}
        problems = [skillkit.Problem('measurements', '测量文件', 'format', f'无法读取测量CSV：{exc}')]
    if args.age is not None:
        try:
            age = skillkit.parse_number(args.age)
            problems += skillkit.check_scalar(manifest, 'age', age)
        except ValueError:
            problems.append(skillkit.Problem('age', '年龄', 'format', '年龄必须为有限数值。'))
    carrier = values.get('apoe4_carrier')
    if carrier is not None and carrier not in (0, 1):
        problems.append(skillkit.Problem('apoe4_carrier', 'APOE ε4携带状态', 'category', '已有基因报告确认无ε4填0、至少一个ε4填1；不接受小数或等位基因数。'))
    second, third = values.get('second_elapsed_years'), values.get('third_elapsed_years')
    if second is not None and third is not None and not 0 < second < third:
        problems.append(skillkit.Problem('third_elapsed_years', '检查时间顺序', 'order', '检查时间必须满足：首次为0，第二次大于0，第三次晚于第二次。'))
    if problems:
        skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        report = args.out / 'report.md'
        body = report.read_text(encoding='utf-8').split('\n', 1)[1]
        report.write_text('\n'.join([f'# {TITLE}', '', *paper_card_lines(), '', body]), encoding='utf-8')
        skillkit.write_result(args.out, manifest, {x['key']: None for x in manifest['outputs']})
        return skillkit.EXIT_INPUT_PROBLEM
    rate = ols_slope([values[f'la_{name}_cm'] for name in ('first', 'second', 'third')], [0, second, third])
    result = contrast_for_rate(rate, int(carrier))
    group = '携带者' if carrier else '非携带者'
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的输入与关联对比', '',
             f'三次左房内径：{values["la_first_cm"]:g}、{values["la_second_cm"]:g}、{values["la_third_cm"]:g} cm；相对首次检查时间：0、{second:g}、{third:g} 年。',
             f'APOE ε4：{group}。左房内径变化率为 {rate:.5f} cm/年。',
             f'相对研究总体平均变化率 {LA_MEAN} cm/年，差值为 {result["la_slope_z"]:.3f} 个研究标准差。', '',
             f'保持APOE组、年龄、性别等条件相同，模型关联的侧脑室年变化差为 **{result["annual_contrast_sd_per_year"]:+.6f} 标准差/年**。',
             f'系数不确定性对应的95%置信区间：{result["annual_contrast_ci_low"]:+.6f} 至 {result["annual_contrast_ci_high"]:+.6f} 标准差/年。', '',
             '参照是同APOE组、左房变化率等于研究总体平均值的模型情境。这里的标准差来自研究中的脑室体积观测；结果不是百分比或毫升，也不是携带者与非携带者的绝对差。',
             '置信区间只传播已发表系数的不确定性，不包括超声测量误差、轨迹估计或跨人群应用误差，不是个人预测区间。',
             '负的关联差只表示相对参照的年变化较低，不能解释为脑室缩小。论文的绝对预测在两组均为扩大。', '',
             '## 适用范围', '',
             '原研究为以非西班牙裔白人为主的Framingham后代队列，超声检查通常相隔约3–4年。三次应为可比的M型左房前后径；左房体积、LAVI、短期测量波动不能替代。其他人群的适用性尚未验证。',
             '使用主随机截距模型；GEE对携带者斜率的证据较弱，加入颅内容积与MRI时间交互后主交互也减弱。该关联不能解释为改变左房大小的治疗效果。', '',
             f'边界: {BOUNDARY}', '']
    (args.out / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
