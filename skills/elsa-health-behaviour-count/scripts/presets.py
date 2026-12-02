"""Taylor et al., medRxiv v1 (2026), Methods/Mediators.

Current smoking, frequent alcohol (>=5 days/week), and physical inactivity
(never/rarely vigorous or moderate exercise) are binary and equally summed.
Results reports a mean score of 1/3. No fitted coefficients are used.
"""
ALCOHOL_DAYS_MIN = 5
BINARY_NO = 0
BINARY_YES = 1
TOTAL_MAX = 3
INPUT_RANGES = {
    'current_smoker_indicator': (0, 1),
    'alcohol_days_per_week': (0, 7),  # calendar count, not alcohol quantity
    'inactive_indicator': (0, 1),
}
INPUT_UNITS = {key: '1' for key in INPUT_RANGES} | {'age': 'a', 'sex': '1'}
LABELS = {
    'smoking_score': '当前吸烟',
    'frequent_alcohol_score': '频繁饮酒',
    'inactivity_score': '缺乏中等或剧烈运动',
}
BOUNDARY = ('这是研究定义的行为计数，不是个人痴呆概率、诊断或干预收益；'
            '低分不代表无风险，分数变化不能解释为痴呆风险变化；'
            '不能据此开始、停止或调整药物。')
TARGET_NOTE = ('目标比较仅重算同一计数；逐项敏感度列举合法离散取值下的分差，'
               '不是导数、治疗效应或痴呆风险变化。饮酒频率不等于饮酒量，'
               '不得把集中饮酒或增加饮酒当作降风险策略。')
