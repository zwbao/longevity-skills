"""Published constants: Rafiq et al. 2026, DOI 10.1038/s41514-026-00467-6.

Slopes and 95% CIs: Table 2. Reference values: Table 3 Q25.
Ranges are input plausibility guards, not study-derived cutoffs.
"""

AGE_RANGE = [45, 85]  # Methods: baseline recruitment ages.
PREDICTORS = {
    "bmi": {
        "key": "bmi_kg_m2", "label_zh": "体质指数", "unit": "kg/m^2",
        "range": [10, 80], "reference": 24.3,
        "coefficients": {
            16: (-0.0038, -0.0045, -0.0031),
            50: (-0.0039, -0.0045, -0.0033),
            78: (-0.0044, -0.0051, -0.0037),
        },
    },
    "grip": {
        "key": "grip_kg", "label_zh": "平均握力", "unit": "kg",
        "range": [0, 120], "reference": 25.3,
        "coefficients": {16: (0.0011, 0.0006, 0.0016)},
    },
}

BOUNDARY = (
    "这是加拿大社区居住、基线日常及工具性日常活动独立的45–85岁成人队列中的条件分位数关联对比，"
    "不是个人三年后步速、三年内步速变化或改变BMI、握力后的因果收益；"
    "不能按当前步速把个人归入某个分位模型，也不用于诊断或用药决策，不能据此开始、停用或调整药物。"
)
