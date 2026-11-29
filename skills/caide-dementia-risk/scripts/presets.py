"""Kivipelto et al., Lancet Neurology 2006, pp 736–738, Tables 2–4.

These are the printed integer scores, not rounded again from the beta values.
"""
TITLE = 'CAIDE 中年痴呆风险评分'
BOUNDARY = ('这是芬兰中年人群模型的估计，适用于存活至约20年后的人群；'
            '不能诊断或排除痴呆，不能保证个人未来结局，目标情景差值不代表干预效果，'
            '不能据此开始或停止用药。')
INPUT_UNITS = {
    'age': 'a', 'sex': '', 'education_years': 'a', 'sbp_mmhg': 'mmHg',
    'bmi_kg_m2': 'kg/m^2', 'total_cholesterol_mmol_l': 'mmol/L',
    'active_binary': '1', 'apoe4_binary': '1',
}
AGE_CUTS = (47, 53)
EDUCATION_CUTS = (7, 10)
MEASURED_CUTS = {'sbp_mmhg': 140, 'bmi_kg_m2': 30, 'total_cholesterol_mmol_l': 6.5}
POINTS = {
    'basic': {'age': (0, 3, 4), 'education_years': (3, 2, 0), 'sex': (0, 1),
              'sbp_mmhg': (0, 2), 'bmi_kg_m2': (0, 2),
              'total_cholesterol_mmol_l': (0, 2), 'active_binary': (1, 0)},
    'apoe': {'age': (0, 3, 5), 'education_years': (4, 3, 0), 'sex': (0, 1),
             'sbp_mmhg': (0, 2), 'bmi_kg_m2': (0, 2),
             'total_cholesterol_mmol_l': (0, 1), 'active_binary': (1, 0),
             'apoe4_binary': (0, 2)},
}
# Methods p736: beta1 already represents the follow-up contribution for 20 years.
# Do not multiply beta1 by 20 or substitute the Table 2 multivariable intercept.
RISK_COEFFICIENTS = {'basic': (-7.406, 0.796, 0.401), 'apoe': (-8.083, 1.020, 0.390)}
CATEGORIES = {
    'basic': [(0, 5, 1.0), (6, 7, 1.9), (8, 9, 4.2), (10, 11, 7.4), (12, 15, 16.4)],
    'apoe': [(0, 5, 0.3), (6, 8, 1.7), (9, 10, 4.6), (11, 12, 4.4), (13, 18, 16.3)],
}
SCREENING_CUTS = {'basic': 9, 'apoe': 10}
MODIFIABLE = ('sbp_mmhg', 'bmi_kg_m2', 'total_cholesterol_mmol_l', 'active_binary')
INTEGER_KEYS = ('age', 'education_years', 'active_binary', 'apoe4_binary')
