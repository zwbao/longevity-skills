"""McIntyre et al., Aging Cell 2026, section 2.7, equation (1)."""

TITLE = "脑网络加权 O’Neill 空间熵"
BOUNDARY = (
    "这是个人脑网络指定邻域的研究性空间熵读数，不是脑龄、疾病诊断、"
    "身体功能评分或未来风险；横断面关联不能证明因果，也不能据此预测减重或运动效果，"
    "不能据此开始或停止用药。"
)
INPUTS = {"p_a_fraction": ("1", (0, 1)), "p_ab_fraction": ("1", (0, 1))}
# Printed in section 2.7; describes upstream extraction, not a tunable parameter.
NEIGHBORHOOD_RADIUS_VOXELS = 3
# Engineering tolerance for decimal input sums/symmetry; not a clinical cutoff.
PROBABILITY_TOLERANCE = 1e-8
