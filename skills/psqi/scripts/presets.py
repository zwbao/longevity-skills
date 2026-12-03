"""Buysse 1989 Appendix, with author PSQI Scoring.doc endpoint clarifications.
See references/contract.md for the exact source and version differences.
"""
LATENCY_UPPER_MIN = (15, 30, 60)
DURATION_LOWER_H = (7, 6, 5)
EFFICIENCY_LOWER_PERCENT = (85, 75, 65)
SUM_UPPER = {'paired': (0, 2, 4, 6), 'disturbance': (0, 9, 18, 27)}
POOR_SLEEP_ABOVE = 5
TOTAL_MAX = 21
HOURS_PER_DAY = 24
MINUTES_PER_HOUR = 60
PERCENT_FACTOR = 100
FREQUENCY_KEYS = tuple(f'q5{x}_frequency_score' for x in 'abcdefghij') + ('q7_medication_score', 'q8_awake_score')
ORDINAL_KEYS = FREQUENCY_KEYS + ('q6_quality_score', 'q9_enthusiasm_score', 'q5j_comment_present')
INPUT_UNITS = {**dict.fromkeys(ORDINAL_KEYS, '1'), 'q1_bedtime_h': 'h', 'q2_latency_min': 'min',
               'q3_getup_h': 'h', 'q4_sleep_h': 'h', 'age': 'a', 'sex': '1'}
COMPONENT_LABELS = {
    'subjective_quality_score': '主观睡眠质量', 'sleep_latency_score': '入睡潜伏期',
    'sleep_duration_score': '睡眠时长', 'sleep_efficiency_score': '习惯性睡眠效率',
    'sleep_disturbance_score': '睡眠干扰', 'medication_score': '助眠药物使用频率',
    'daytime_dysfunction_score': '日间功能障碍'}
BOUNDARY = '本报告仅反映过去一个月自报的睡眠质量；不能诊断或排除失眠、睡眠呼吸暂停或精神疾病，不能推算寿命或治疗收益，也不能据此开始或停用药物。'
VERSION_NOTE = '按作者官方计分说明（含2005年Q5j修订）计算；7小时归0分、睡眠效率85%归0分，1989年附录的区间写法存在差异。'
