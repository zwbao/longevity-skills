"""Brunetti et al., medRxiv 2026, Supplementary Table S6, MI column.

Unstandardised FI-unit coefficients. Reference levels have printed coefficient 0.
Age/wealth centring constants are NOT approximated: they cancel in this contrast.
"""
TITLE = "衰弱轨迹固定效应差值"
BOUNDARY = "预印本，未经同行评审；这是墨西哥队列中的条件关联差值，不是个人绝对衰弱指数、干预效果或寿命预测，不能据此开始或停止用药。"
AGE = 0.00131
AGE_TIME = 0.00029
MAIN = {
    "sex": {1: 0.0, 2: 0.01412},
    "education": {1: 0.0, 2: -0.01178, 3: -0.01474},
    "rural": {0: 0.0, 1: 0.00667},
    "vigorous_activity": {0: 0.0, 1: -0.00500},
    "smoking": {0: 0.0, 1: 0.00767, 2: -0.00807},
    "self_rated_health": {1: 0.0, 2: 0.02521, 3: 0.04126, 4: 0.10004, 5: 0.16982},
    "drinking": {0: 0.0, 1: -0.00540},
    "insurance": {0: 0.0, 1: 0.00095},
    "cognition": {1: 0.0, 2: 0.13899, 3: 0.00198, 4: 0.14903},
}
INTERACTIONS = {
    "sex": {1: 0.0, 2: 0.00087},
    "drinking": {0: 0.0, 1: -0.00072},
    "cognition": {1: 0.0, 2: -0.00571, 3: 0.00022, 4: -0.00327},
}
# Retained for source auditing only; equal-time, equal-wealth contrasts cancel these.
CANCELLED = {"intercept": 0.06637, "time": 0.00227, "time_squared": 0.00006,
             "time_cubed": 0.0000163, "wealth_gbp": -0.0000000260}
CATEGORIES = {key: tuple(terms) for key, terms in MAIN.items()}
INPUT_UNITS = {"age": "a", "sex": "1", "reference_age_years": "a", "time_years": "a",
               **{key: "1" for key in MAIN if key != "sex"}}
TARGET_KEYS = tuple(key for key in MAIN if key != "sex")
SCENARIO_NOTE = "目标仅表示替换基线资料后的关联情景，不代表可实现的干预效果。负的吸烟或饮酒系数不能解释为保护作用，不能用来推荐吸烟、饮酒或取消医保；年龄、性别、参照年龄和随访时间不能设为干预目标。"
