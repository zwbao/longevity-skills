"""Frozen coefficients: Genome Medicine 18, 126 (2026), Table 3.

No intercept or baseline survival is needed for a ratio of hazards.
Use the printed three-decimal coefficients consistently; do not recover
extra precision by taking logs of the rounded hazard ratios.
"""
COEFFICIENTS = {
    "cg10752406_beta": -5.853,
    "age_years": 0.054,
    "male_indicator": 0.020,
    "apoe4_count": 0.686,
    "mmse_score": -0.213,
    "education_years": -0.014,
}
UNITS = {
    "cg10752406_beta": "1",
    "age_years": "a",
    "male_indicator": "1",
    "apoe4_count": "1",
    "mmse_score": "score",
    "education_years": "a",
}
DISCRETE = {"male_indicator": (0, 1), "apoe4_count": (0, 1, 2),
            "mmse_score": tuple(range(31))}
TITLE = "AZU1 甲基化与认知病程进展的模型对照"
BOUNDARY = (
    "这是观察性研究模型相对指定参照的危险比，不是个人绝对发病概率、诊断或治疗效果；"
    "不能据此开始、停止或调整药物，也不能把改变甲基化或量表得分解释为降低患病风险。"
)
SCENARIO_NOTE = (
    "仅为固定其他条件的数学情境比较，不是干预效果或健康目标。"
    "年龄、性别、APOE 和既往受教育年数不作为可改变的治疗目标；"
    "甲基化和 MMSE 的变化也没有在本研究中被证明可通过干预改变病程。"
)
