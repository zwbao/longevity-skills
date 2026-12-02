"""Frozen method constants: Kivipelto et al., Lancet Neurol 2006;5:735–741.
Table 2 p737 supplies category cutoffs and integer points; Methods p736
supplies the score-to-probability coefficients. No fitted/reconstructed values.
"""
INPUT_UNITS = {
    'age': 'a', 'sex': '', 'education_years': 'a', 'sbp_mmhg': 'mmHg',
    'bmi_kg_m2': 'kg/m^2', 'tc_mmol_l': 'mmol/L', 'active': '1', 'apoe_e4': '1',
}
AGE_LIMITS = (39, 64)  # Observed baseline range, Results p737.
AGE_CUTS = (47, 53)
EDUCATION_CUTS = (7, 10)
THRESHOLDS = {'sbp_mmhg': 140, 'bmi_kg_m2': 30, 'tc_mmol_l': 6.5}
POINTS = {
    1: {'age': (0, 3, 4), 'education': (3, 2, 0), 'sex': 1,
        'sbp': 2, 'bmi': 2, 'cholesterol': 2, 'inactivity': 1},
    2: {'age': (0, 3, 5), 'education': (4, 3, 0), 'sex': 1,
        'sbp': 2, 'bmi': 2, 'cholesterol': 1, 'inactivity': 1, 'apoe': 2},
}
# beta1 is ALREADY the 20-year contribution; do not multiply it by 20.
COEFFICIENTS = {1: (-7.406, 0.796, 0.401), 2: (-8.083, 1.020, 0.390)}
SCORE_CUTOFFS = {1: 9, 2: 10}  # Results p738; screening, not diagnosis.
MODIFIABLE = ('sbp_mmhg', 'bmi_kg_m2', 'tc_mmol_l', 'active')
BOUNDARY = ('这是芬兰中年幸存者队列的观察性风险模型，适用对象为基线39–64岁且存活至约20年后的人；'
            '不能诊断痴呆、保证个人未来结局或直接代表中国人群风险。目标情景的模型变化不是干预效果，'
            '不能据此开始或停用药物。')
LEVER_NOTE = ('只比较用户给定目标下的模型数值；年龄、性别、教育和APOE保持固定。'
              '积分在分界点发生跳变，同一档内变化可能为零；这不表示健康效应为零。模型差值不是治疗获益。')
