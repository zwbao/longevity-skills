"""Colcord et al., GeroScience 2026, doi:10.1007/s11357-026-02516-0.

Methods / Gait speed and Cognition; Table 2, demographic-adjusted columns.
These are cohort categories and associations, not an individual risk equation.
"""
DISTANCE_M = 4
CUTOFFS = {"female": 0.56, "male": 0.69}
COHORT_AGE_RANGE = (90.0, 103.3)
# Engineering checks, not thresholds estimated by the paper.
TIME_RANGE_S = (1, 400)
AGE_INPUT_RANGE = (90, 120)
COHORT_ASSOCIATIONS = {
    "female": {
        "none": (1.0, None, None),
        "slow_gait": (1.33, 1.03, 1.72),
        "impaired_cognition": (1.06, 0.83, 1.36),
        "both": (1.35, 1.06, 1.73),
    },
    "male": {
        "none": (1.0, None, None),
        "slow_gait": (1.70, 1.15, 2.50),
        "impaired_cognition": (1.75, 1.21, 2.53),
        "both": (2.34, 1.66, 3.30),
    },
}
GROUP_LABELS = {
    "none": "未达到慢步速定义，且无认知损害（参照组）",
    "slow_gait": "仅慢步速",
    "impaired_cognition": "仅认知损害",
    "both": "慢步速与认知损害并存",
}
COGNITION_LABELS = {"none": "无认知损害", "cind": "认知损害无痴呆（CIND）", "dementia": "痴呆"}
SEX_VALUES = {"male": "male", "m": "male", "男": "male", "男性": "male",
              "female": "female", "f": "female", "女": "female", "女性": "female"}
COGNITION_VALUES = {
    "none": "none", "no cognitive impairment": "none", "无认知损害": "none",
    "cind": "cind", "cognitive impairment no dementia": "cind", "认知损害无痴呆": "cind",
    "dementia": "dementia", "痴呆": "dementia",
}
BOUNDARY = (
    "本报告只按研究队列切点分组，所附发生率比是群体关联，不是你的跌倒概率或预计跌倒次数；"
    "切点尚非临床验证阈值，不能据此诊断、限制活动、选择助行器或开始、停用任何药物。"
)
