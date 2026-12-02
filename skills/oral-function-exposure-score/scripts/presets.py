"""Frozen ECS constants: Methods; Appendix Table A3 and Figure A8.

The age input guard is software validation, not a paper-derived upper age limit.
No regression coefficients or population prevalences enter the personal score.
"""

MEASUREMENTS = {
    "eating_discomfort_exposed_binary": ("1", (0, 1)),
    "food_avoidance_exposed_binary": ("1", (0, 1)),
    "poor_fair_oral_health_binary": ("1", (0, 1)),
}
COMPONENTS = (
    ("eating_discomfort_exposed_binary", "exposure_a_score", "过去12个月因口腔问题进食不适"),
    ("food_avoidance_exposed_binary", "exposure_b_score", "过去12个月因口腔问题回避食物"),
    ("poor_fair_oral_health_binary", "exposure_c_score", "自评口腔健康差或一般"),
)
EXPOSURE_POINTS = {0: 0, 1: 1}
CATEGORIES = {0: "No Exposure", 1: "Low Exposure", 2: "Medium Exposure", 3: "High Exposure"}
CATEGORY_ZH = {"No Exposure": "无暴露", "Low Exposure": "低暴露",
               "Medium Exposure": "中暴露", "High Exposure": "高暴露"}
MAX_SCORE = 3
STUDY_MIN_AGE = 65
BOUNDARY = (
    "预印本，未经同行评审；本报告仅按研究定义计数三项口腔问题暴露，不是衰弱诊断，"
    "不预测个人孤独、跌倒或照护概率，不推断因果或改善口腔状况的干预效果，不能据此开始或停止药物。"
)
