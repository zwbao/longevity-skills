"""Maihofer et al., medRxiv 2026, Figure 2. Only a printed median comparison."""

INPUT_KEY = "cg05917797_m_value"
INPUT_UNIT = "1"
# Broad input-error guard, not a physiological interval or a paper-derived cutoff.
INPUT_RANGE = (-20, 20)
MEDIAN_M_VALUE = 4.66
# Methods, Study Population: WHIMS enrollment ages and sex.
DERIVATION_AGES = (65, 79)
BOUNDARY = (
    "预印本，未经同行评审；这里只对照研究中印出的血液甲基化中位数，"
    "不提供个人痴呆概率、诊断或治疗建议，不表示改变甲基化就能改变痴呆风险，"
    "不能据此开始或停止用药。"
)
COMPARISON_LABELS = {
    "below_printed_median": "低于论文印出的中位数",
    "above_printed_median": "高于论文印出的中位数",
    "at_printed_median_unassigned": "等于论文印出的中位数，研究组归属未确定",
}
