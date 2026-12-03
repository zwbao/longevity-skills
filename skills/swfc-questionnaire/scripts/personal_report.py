"""Offline raw SWFC questionnaire scoring, fixed to medRxiv v1 English Table 2."""
import argparse
from pathlib import Path

import skillkit
from paper_card import lines as paper_card_lines
from presets import (BOUNDARY, ITEM_KEYS, ITEM_LABELS, ITEM_MAX, ITEM_MIN,
                     RESPONSE_LABELS_ZH, TOTAL_MAX)

TITLE = '主观寻词困难问卷原始评分'


def calculate(values):
    scores = {}
    for index, key in enumerate(ITEM_KEYS, 1):
        value = values[key]
        if not ITEM_MIN <= value <= ITEM_MAX or int(value) != value:
            raise ValueError(f'{key}: expected an integer response from 0 to 5')
        scores[f'item_{index:02d}_score'] = int(value)
    return {**scores, 'swfc_total_score': sum(scores.values())}


def with_card(text):
    first, *rest = text.splitlines()
    return '\n'.join([first, '', *paper_card_lines(), '', *rest]) + '\n'


def collect(path, manifest, age, sex):
    try:
        collected = skillkit.collect_file(path, manifest)
        values, problems = dict(collected.values), list(collected.problems)
        for name in collected.unmatched:
            problems.append(skillkit.Problem(name, name, 'unknown',
                            f'无法识别项目「{name}」，请核对英文Table 2的题序。'))
    except (OSError, ValueError, UnicodeError, AttributeError) as exc:
        values = {}
        problems = [skillkit.Problem('file', '问卷文件', 'file', f'无法读取问卷表：{exc}')]
    for key, value in values.items():
        if not value.is_integer():
            problems.append(skillkit.Problem(key, key, 'value',
                            f'{key}必须是整数选项；未知或未作答不能填0。'))
    age_value = None
    if age is not None:
        try:
            age_value = skillkit.parse_number(age)
            problems += skillkit.check_scalar(manifest, 'age', age_value)
        except ValueError:
            problems.append(skillkit.Problem('age', '年龄', 'parse', '年龄应填写有限的数值（岁）。'))
    if sex is not None and sex not in ('male', 'female', '男', '女', '1', '0'):
        problems.append(skillkit.Problem('sex', '性别', 'value',
                        '性别可省略，或填male/男/1、female/女/0。'))
    return values, problems, age_value


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument('--measurements', type=Path)
    parser.add_argument('--age', help='可选，仅作背景，不改变得分')
    parser.add_argument('--sex', help='可选，仅作背景，不改变得分')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ('result.json', 'problems.json'):
        (args.out / name).unlink(missing_ok=True)
    manifest = skillkit.load_manifest(__file__)
    values, problems, age = collect(args.measurements, manifest, args.age, args.sex)
    if problems:
        report = skillkit.write_problems(args.out, problems, TITLE, BOUNDARY)
        report.write_text(with_card(report.read_text(encoding='utf-8')), encoding='utf-8')
        return skillkit.EXIT_INPUT_PROBLEM
    result = calculate(values)
    lines = [f'# {TITLE}', '', *paper_card_lines(), '', '## 你的结果', '',
             f"原始总分：**{result['swfc_total_score']}**。",
             f'逐项等权相加，理论范围为0–{TOTAL_MAX}；这是题数与单项范围的算术边界，不是疾病切点。',
             '分数越高，表示本人报告的寻词困难及相关影响越频繁；该研究未建立临床分档阈值。',
             '', '| 项目 | 题意提示 | 回答 | 得分 |', '|---:|---|---|---:|']
    for index, label in enumerate(ITEM_LABELS, 1):
        score = result[f'item_{index:02d}_score']
        lines.append(f'| {index} | {label} | {RESPONSE_LABELS_ZH[score]} | {score} |')
    if age is not None:
        lines += ['', f'年龄：{age:g}岁（不参与计分）。']
        low, high = manifest['population']['age_years']
        if not low <= age <= high:
            lines.append('年龄超出该研究实际样本范围，分数的解释未由该研究验证。')
    if args.sex is not None:
        lines.append(f"性别：{'男' if args.sex in ('male', '男', '1') else '女'}（不参与计分）。")
    lines += ['', '填写参照为当前与10年前的比较，不是最近两周或一年。',
              '本报告采用英文Table 2题序；第27项指感到被他人冷落，不能用法文补充表重复的第26项代替。',
              '中文题意仅作说明，尚无本研究的中文验证；原始研究为有阿尔茨海默病家族史、主要高教育程度白人的老年人样本。',
              '不输出因子分或标准分。低总分不能排除认知问题，高总分也不表示已患认知障碍。',
              '问卷包含请人帮助等应对方式；降低帮助频率不能解释为改善健康，不能以压低答案作为干预目标。',
              '', f'边界: {BOUNDARY}']
    (args.out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    skillkit.write_result(args.out, manifest, result)
    print(args.out / 'report.md')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
