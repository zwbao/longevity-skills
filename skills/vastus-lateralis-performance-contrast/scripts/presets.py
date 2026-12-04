"""Printed parameters: Phillip et al., GeroScience 2026, Tables S3–S4.

No intercept, trial-arm effect, sex main effect or covariance is inferred.
Input guardrails are engineering checks, not diagnostic or observed ranges.
"""

THICKNESS_KEYS = ("vl_thickness_mm", "reference_vl_thickness_mm")
INPUT_UNITS = {THICKNESS_KEYS[0]: "mm", THICKNESS_KEYS[1]: "mm", "age": "a", "eligible": "1"}
THICKNESS_RANGE = (1, 60)
AGE_RANGE = (65, 120)
# S3, beta in m/s per mm; women are the reference sex.
GS_WOMEN = 0.037
GS_MEN_INTERACTION = -0.026
GS_WOMEN_CI = (0.022, 0.051)
# S4, IRR per mm, common to both sexes.
STS_IRR = 1.24
STS_IRR_CI = (1.00, 1.53)

TITLE = "股外侧肌厚度与身体功能的同条件比较"
BOUNDARY = ("这是急性住院且有步行受限老年人群中的观察性关联换算，不是个人实际步速、"
            "起立次数、恢复速度、跌倒或死亡风险预测；肌厚情景变化不代表增肌干预效果，"
            "不用于诊断或用药决策，不能据此开始、停用或调整药物。")
