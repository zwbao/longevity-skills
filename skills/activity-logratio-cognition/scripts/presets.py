"""Frozen constants: Callow et al. 2026, Table 3 and Supplementary Table 1.

Only the unambiguous MVPA-to-low-LIPA contrast is implemented. Do not sum
coefficients from separately fitted contrasts.
"""
KEYS = ("mvpa_min", "low_lipa_min")
UNIT = "min"
MIN_POSITIVE_MINUTES = 1  # positive count of 1-minute classified epochs
DAY_MINUTES = 1440
AGE_RANGE = (76, 95)  # Table 2; applicability guard, not an equation term.
# Methods, Physical activity measurement: 1-minute vector-magnitude counts.
LOW_LIPA_COUNTS = (1853, 2860)  # lower inclusive, upper exclusive
MVPA_COUNTS_FROM = 5290
DOMAINS = ("global", "memory", "executive", "language")
LABELS = {"global": "总体认知", "memory": "记忆", "executive": "执行功能/处理速度", "language": "语言"}
COEFFICIENTS = {
    "model1": dict(zip(DOMAINS, (0.137, 0.113, 0.150, 0.088))),
    "model2": dict(zip(DOMAINS, (0.1118, 0.0939, 0.1229, 0.0626))),
}
BOUNDARY = "这是老年人横断面研究中的活动时间比例关联，不是个人认知分数、痴呆风险或改变活动后的疗效预测；不能据此开始或停止药物，也不能把低强度轻活动的负关联理解为应减少活动。"
TITLE = "活动时间对数比与认知关联"
