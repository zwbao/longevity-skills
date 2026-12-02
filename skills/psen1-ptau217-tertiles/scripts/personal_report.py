#!/usr/bin/env python3
"""Compare an assay-matched plasma concentration to printed cohort tertiles."""
import argparse
import math
from decimal import Decimal
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, CONTEXT_KEYS, LABELS, PTAU_KEY, PTAU_UNIT,
                     TERTILE_CUTOFFS, UPPER_COHORT_FIVE_YEAR_PCT, UPPER_COHORT_N)

TITLE = 'PSEN1 E280A 家系血浆 pTau217 三分位比较'


def classify(value):
    low, high = TERTILE_CUTOFFS
    if value < low:
        return 'lower'
    if value > high:
        return 'upper'
    return 'middle'


def with_card(text):
    rows = text.splitlines()
    return '\n'.join([rows[0], '', *paper_card_lines(), '', *rows[1:]]) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='采样时年龄，岁')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = skillkit.load_manifest(__file__)
    # Always replace stale results, even if the next input is unreadable.
    skillkit.write_result(args.out, manifest, {'ptau217_tertile': None})
    (args.out / 'problems.json').unlink(missing_ok=True)
    try:
        collected = skillkit.collect_file(args.measurements, manifest)
    except (OSError, ValueError) as exc:
        collected = skillkit.Collected(problems=[skillkit.Problem(
            'measurements', '测量文件', 'format', f'无法读取测量表：{exc}。请提供 item,value,unit 格式的 CSV。')])
    problems = list(collected.problems)
    source = collected.sources.get(PTAU_KEY)
    if source is not None and not source['unit'].strip():
        problems.append(skillkit.Problem(PTAU_KEY, '血浆 pTau217', 'unit_missing',
            '血浆 pTau217 必须明确填写原报告单位，不能猜测 pg/mL 或 ng/mL。'))
    try:
        age = None if args.age is None else float(args.age)
        if age is not None and not math.isfinite(age):
            raise ValueError
    except ValueError:
        age = None
        problems.append(skillkit.Problem('age', '检测时年龄', 'format', '检测时年龄须为有限数值，单位为岁。'))
    problems += skillkit.check_scalar(manifest, 'age', age)
    specs = {s['key']: s for s in manifest['inputs']}
    for key in CONTEXT_KEYS:
        if key in collected.values and collected.values[key] != 1:
            problems.append(skillkit.Problem(key, specs[key]['label_zh'], 'applicability',
                f"{specs[key]['label_zh']}必须已确认为 1；当前输入不符合本方法适用条件。{specs[key]['note_zh']}"))
    if problems:
        path = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        path.write_text(with_card(path.read_text(encoding='utf-8')), encoding='utf-8')
        print(path)
        return skillkit.EXIT_INPUT_PROBLEM

    # skillkit selects and validates the unit factor. Multiply its parsed input
    # in decimal arithmetic so 0.000476 ng/mL does not become 0.47600000000000003.
    # No rounding to the printed three decimal places and no clinical tolerance.
    value = float(Decimal(str(skillkit.parse_number(source['value'])))
                  * Decimal(str(source['factor'])))
    category = classify(value)
    low, high = TERTILE_CUTOFFS
    rows = [f'# {TITLE}', '', '## 你的分层', '',
            f'采样时年龄：{age:g} 岁。血浆 pTau217：{value:g} {PTAU_UNIT}。', '',
            f'相对论文队列的结果：**{LABELS[category]}**。', '',
            f'论文区间：低于 {low:g}；{low:g} 至 {high:g}（含两端）；高于 {high:g} {PTAU_UNIT}。', '',
            '这是相对研究样本的三分位比较，不等同于阴性、中间或阳性诊断。', '',
            '## 队列背景', '',
            f'正文与图 4d 的最高三分位组有 {UPPER_COHORT_N} 名携带者；'
            f'五年进展至轻度认知障碍（MCI）或痴呆的 Kaplan–Meier 估计为 {UPPER_COHORT_FIVE_YEAR_PCT:g}%。'
            '这一比例是研究人群的背景信息，不是你的个人发病概率。', '',
            '该分组分析合并治疗组与安慰剂组；研究未检出显著治疗效应，不代表证实治疗与安慰剂完全等效。'
            '不从曲线目测其他组的精确五年概率，也不把双阈值分组的进展率移用于三分位组。', '',
            '## 验证状态', '',
            '仍在验证（draft）：切点已核对并测试边界，但论文未提供可独立复现的个人测量算例。'
            '浓度下降后跨入另一区间，不能解释为个人风险下降或治疗获益。']
    if collected.unmatched:
        rows += ['', '未参与计算的行：' + '、'.join(collected.unmatched) + '。']
    rows += ['', f'边界: {BOUNDARY}']
    path = args.out / 'report.md'
    path.write_text(with_card('\n'.join(rows)), encoding='utf-8')
    skillkit.write_result(args.out, manifest, {'ptau217_tertile': category})
    print(path)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
