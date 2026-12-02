"""Colcord et al., GeroScience 2026, Methods and Table 2.

Only the sex-specific demographic-adjusted columns are used. These are
published group associations, not a fitted individual risk equation.
"""
TITLE = '九十岁以上人群的步速与认知跌倒关联分组'
BOUNDARY = ('本报告只按研究定义分组并列出对应人群的跌倒发生率比，不是个人跌倒概率，'
            '不是临床验证的高低风险判定，也不能预测加快步速后的获益；不能据此限制活动、'
            '决定助行器或开始、停止药物。')
INPUT_KEY = 'walk_4m_time_s'
INPUT_UNIT = 's'
TIME_RANGE = (1, 300)  # Input sanity limits, not study eligibility cutoffs.
DISTANCE_M = 4.0
ACCELERATION_M = 0.6
DECELERATION_M = 1.5
CUTOFFS = {'female': 0.56, 'male': 0.69}
AGE_RANGE = (90, 103.3)
SEX_AGE_MAX = {'female': 103.3, 'male': 101.9}
COHORT_N = 1099
COHORT_FEMALE_N = 749
COHORT_MALE_N = 350
COHORT_MEAN_AGE = 93.2
COHORT_MEAN_FOLLOWUP_YEARS = 4.0
COHORT_WHITE_PERCENT = 98.6
GROUP_LABELS = {
    'none': '未达到慢步速定义且无认知损害',
    'slow_gait': '仅慢步速',
    'impaired_cognition': '仅认知损害',
    'both': '慢步速与认知损害并存',
}
COGNITION_LABELS = {'normal': '无认知损害', 'cind': '认知损害但无痴呆（CIND）', 'dementia': '痴呆'}
SEX_LABELS = {'female': '女性', 'male': '男性'}
TABLE_2 = {
    'female': {'none': (1.0, None, None),
               'slow_gait': (1.33, 1.03, 1.72),
               'impaired_cognition': (1.06, 0.83, 1.36),
               'both': (1.35, 1.06, 1.73)},
    'male': {'none': (1.0, None, None),
             'slow_gait': (1.70, 1.15, 2.50),
             'impaired_cognition': (1.75, 1.21, 2.53),
             'both': (2.34, 1.66, 3.30)},
}


def classify(speed, sex, cognition):
    slow = speed < CUTOFFS[sex]  # Strictly below; equality is not slow gait.
    impaired = cognition in ('cind', 'dementia')
    if slow and impaired:
        return 'both'
    if slow:
        return 'slow_gait'
    return 'impaired_cognition' if impaired else 'none'


def lookup_group(sex, group):
    irr, lower, upper = TABLE_2[sex][group]
    return {'gait_cognition_group': group, 'sex_stratum': sex,
            'group_irr': irr, 'ci_lower': lower, 'ci_upper': upper}
