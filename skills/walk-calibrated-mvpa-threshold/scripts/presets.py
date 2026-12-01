"""Hyvärinen et al. 2026, Methods / Exposure; no fitted constants."""
ABSOLUTE_THRESHOLD = 142  # J/kg/min, net PAEE (2 MET above basal).
COHORT_WALK_MEAN = 187  # J/kg/min, original sample mean; never re-estimate.
INPUT_UNITS = {"walk_paee_j_kg_min": "J/kg/min", "age": "a"}
# Engineering input guards, NOT published reference intervals.
INPUT_RANGES = {"walk_paee_j_kg_min": (1, 2000), "age": (75, 85)}
BOUNDARY = (
    "本报告仅按研究方法换算活动强度阈值，不是运动处方，不预测个人身体功能变化、"
    "失能概率或寿命；不能据此开始、停用或调整药物。"
)
