"""Method: Burch et al., medRxiv 2026, Methods / Video-based gait analysis.

No fitted coefficients are needed for next opposite-foot event minus start event.
Timestamp and interval limits below are interface guards, not clinical cutoffs.
"""
PAIRS = {
    "ss": ("ss_heel_strike_s", "ss_next_opposite_heel_strike_s"),
    "fast": ("fast_heel_strike_s", "fast_next_opposite_heel_strike_s"),
}
PACE_LABELS = {"ss": "自选步行", "fast": "最快舒适步行"}
TIMESTAMP_RANGE_S = (0, 3600)
MAX_INTERVAL_S = 10
RECRUITMENT_MIN_AGE = 65  # Methods: registry inclusion age, not observed minimum.
BOUNDARY = "这里只计算已确认的相邻异侧足跟着地事件之间的单步步时，不自动识别视频，不作衰弱诊断或风险预测，也不能据此开始、停止或调整药物。"
