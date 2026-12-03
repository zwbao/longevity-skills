"""Published context and the descriptive ratio; no fitted memory model.

Source: Ding & Chan, GeroScience 2026, doi:10.1007/s11357-026-02454-x.
Methods / Questionnaires / Lifestyle: daily food-category volumes estimated
using a bowl reference; plant protein food volume divided by total protein
food volume. Results / Multivariate associations with verbal memory, Fig 1d:
approximate peak interval. The interval is context, never a clinical cutoff.
"""

INPUT_UNITS = {"plant_food_bowl_equivalents": "1", "animal_food_bowl_equivalents": "1"}
BOWL_RANGE = (0, 100)  # Product input-error guard, not a published intake limit.
STUDY_AGES = (60, 80)
APPROXIMATE_PEAK = (0.35, 0.40)
BOUNDARY = (
    "本报告只计算按同一参照碗估计的植物蛋白食物体积占比；横断面关联不能证明因果，"
    "不能预测个人记忆分数、痴呆风险或寿命，也不是个人摄入目标，不能据此开始或停止药物。"
)


def compute(plant, animal):
    """Volumes use a common bowl reference; their unit cancels in the ratio."""
    ratio = plant / (plant + animal)
    return {"plant_food_volume_ratio": ratio, "plant_food_volume_pct": ratio * 100}
