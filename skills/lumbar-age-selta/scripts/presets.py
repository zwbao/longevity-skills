"""Luo et al. (2026), Methods Eqs. (8)–(9), following paragraph, and Fig. 5.

This is a downstream age-difference calculator. No fitted MRI model is embedded.
Input bounds are engineering guards, not paper-derived normal reference intervals.
"""

SELTA_CUTOFF_YEARS = 3
STUDY_AGE_RANGE = (11, 80)  # Results: Statement of research datasets.
CHRONOLOGICAL_RANGE = (0, 120)
PREDICTION_RANGE = (0, 150)
SEGMENTS = {"l3_l4": "L3–L4", "l4_l5": "L4–L5", "l5_s1": "L5–S1"}
BASELINE_KEY = "l1_l3_predicted_age_years"
AGE_KEYS = (BASELINE_KEY, *(f"{s}_predicted_age_years" for s in SEGMENTS))
OUTPUT_KEYS = ("baseline_age_delta_years", *(
    f"{s}_{suffix}" for s in SEGMENTS
    for suffix in ("age_selta_years", "absolute_selta_years", "threshold_status")
))
STATUS_TEXT = {
    "above_positive_threshold": "正向差值超过 3 年：达到论文探索性影像预警界限",
    "within_absolute_threshold": "差值绝对值在 3 年以内（含边界）：未超过论文界限，不代表排除退变",
    "negative_threshold_disagreement": "负向差值的绝对值超过 3 年；原文两种阈值表述在此不一致，不归为正常或高风险",
}
BOUNDARY = (
    "本报告仅对本文方法已生成的腰椎分节段预测年龄计算差值，并对照探索性影像界限；"
    "不从原始 MRI 估龄，不诊断椎间盘退变，不预测腰痛、神经症状或个人发病概率，"
    "不据此决定治疗、手术或复查间隔，不能据此开始或停用药物。"
)
