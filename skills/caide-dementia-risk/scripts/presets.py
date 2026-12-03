"""Frozen facts: Kivipelto et al., Lancet Neurology 2006;5:735–741.

Table 2: use the printed Score columns, not re-rounding the beta columns.
Page 736: score-to-risk regression, distinct from Table 2 factor regression.
Table 3: observed grouped proportions, distinct from equation predictions.
"""
AGE_CUTS = (47, 53)
EDUCATION_CUTS = (6, 10)
THRESHOLDS = {'sbp_mmhg': 140, 'bmi_kg_m2': 30, 'total_cholesterol_mmol_l': 6.5}
CATEGORY_NAMES = {'sbp_mmhg': ('le140', 'gt140'), 'bmi_kg_m2': ('le30', 'gt30'),
                  'total_cholesterol_mmol_l': ('le6.5', 'gt6.5')}
SCORES = {
    1: {
        'age': {'lt47': 0, '47to53': 3, 'gt53': 4},
        'education_years': {'ge10': 0, '7to9': 2, 'le6': 3},
        'sex': {'female': 0, 'male': 1},
        'sbp_mmhg': {'le140': 0, 'gt140': 2},
        'bmi_kg_m2': {'le30': 0, 'gt30': 2},
        'total_cholesterol_mmol_l': {'le6.5': 0, 'gt6.5': 2},
        'physical_activity_active': {'active': 0, 'inactive': 1},
    },
    2: {
        'age': {'lt47': 0, '47to53': 3, 'gt53': 5},
        'education_years': {'ge10': 0, '7to9': 3, 'le6': 4},
        'sex': {'female': 0, 'male': 1},
        'sbp_mmhg': {'le140': 0, 'gt140': 2},
        'bmi_kg_m2': {'le30': 0, 'gt30': 2},
        'total_cholesterol_mmol_l': {'le6.5': 0, 'gt6.5': 1},
        'physical_activity_active': {'active': 0, 'inactive': 1},
        'apoe_e4_carrier': {'non_e4': 0, 'e4': 2},
    },
}
# beta1 is ALREADY the follow-up contribution for 20 years; do not multiply by 20.
RISK_COEFFICIENTS = {1: (-7.406, 0.796, 0.401), 2: (-8.083, 1.020, 0.390)}
GROUPS = {
    1: [(0, 5, 1.0), (6, 7, 1.9), (8, 9, 4.2), (10, 11, 7.4), (12, 15, 16.4)],
    2: [(0, 5, 0.3), (6, 8, 1.7), (9, 10, 4.6), (11, 12, 4.4), (13, 18, 16.3)],
}
CUTOFFS = {1: 9, 2: 10}  # Results p.738, >= cutoffs, not diagnostic thresholds.
SCORE_MAX = {1: 15, 2: 18}
DERIVATION_AGES = (39, 64)
INPUT_UNITS = {'age': 'a', 'sex': '1', 'education_years': 'a', 'sbp_mmhg': 'mmHg',
               'bmi_kg_m2': 'kg/m^2', 'total_cholesterol_mmol_l': 'mmol/L',
               'physical_activity_active': '1', 'apoe_e4_carrier': '1'}
# Age limits reflect the derivation sample. Other ranges are input sanity guards,
# not published normal ranges, treatment goals, or claims of model validation.
INPUT_RANGES = {'age': DERIVATION_AGES, 'sex': (0, 1), 'education_years': (0, 30),
                'sbp_mmhg': (60, 260), 'bmi_kg_m2': (10, 80),
                'total_cholesterol_mmol_l': (1, 20), 'physical_activity_active': (0, 1),
                'apoe_e4_carrier': (0, 1)}
MODIFIABLE = ('sbp_mmhg', 'bmi_kg_m2', 'total_cholesterol_mmol_l', 'physical_activity_active')
# Numerical probes are interface choices, not biological or paper coefficients.
PROBE_STEPS = {'age': 1, 'education_years': 1, 'sbp_mmhg': 1, 'bmi_kg_m2': .1,
               'total_cholesterol_mmol_l': .1}
ACTIVITY_NOTE = '活跃=每周至少两次闲暇体力活动，每次至少20–30分钟并引起出汗和气促；否则为不活跃。'
BOUNDARY = ('这是芬兰中年队列的观察性模型，估计以随后约20年存活并接受随访为前提；'
            '不是痴呆诊断，也未在本技能中验证为中国人群的准确个人概率。'
            '改变输入后的模型差值不等于干预获益，不能据此开始或停用药物。')
LEVER_NOTE = ('分档评分在同一档内不会改变；敏感度是注明步长的有限变化，不是连续导数。'
              '目标仅采用你提供的血压、BMI、总胆固醇或体力活动情景，不是推荐目标，'
              '模型风险差不等于改变这些指标能带来的实际风险下降。年龄、性别、教育和基因型不作为干预目标。')
