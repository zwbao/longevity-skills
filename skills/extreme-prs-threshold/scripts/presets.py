"""Ward et al. 2026, Table 3 and Figure 2; no estimated constants."""

PRS_KEY = "prs_z"
PRS_UNIT = "1"
PRS_RANGE = (-20, 20)  # Software sanity range, not a validated population range.
MIN_STUDY_AGE = 65
CONFIGS = {
    "AMR": {"label": "美洲混合祖源", "cutoff": 0.543,
            "id": "bellenguez-2022-ldpred2-nosparse-p0.018-h2-0.05",
            "description": "Bellenguez 2022；LDpred2 non-sparse；P=0.018，h²=0.05",
            "cases": 11, "controls": 1},
    "AFR": {"label": "非洲祖源", "cutoff": 0.485,
            "id": "bellenguez-2022-lassosum-s0.9-lambda0.00162",
            "description": "Bellenguez 2022；Lassosum；s=0.9，λ=0.00162",
            "cases": 12, "controls": 0},
    "EAS": {"label": "东亚祖源", "cutoff": 0.398,
            "id": "kunkle-2019-lassosum-s1-lambda0.00264",
            "description": "Kunkle 2019；Lassosum；s=1，λ=0.00264",
            "cases": 12, "controls": 1},
    "EUR": {"label": "欧洲祖源", "cutoff": 0.619,
            "id": "kunkle-2019-lassosum-s0.9-lambda0.00264",
            "description": "Kunkle 2019；Lassosum；s=0.9，λ=0.00264",
            "cases": 42, "controls": 0},
}
APOE_DIPLOTYPES = {"e22", "e23", "e24", "e33", "e34", "e44"}
STANDARDIZATION = "study-matched"
BOUNDARY = (
    "预印本，未经同行评审。本结果只比较同配置、同标准化尺度的 PRS 与研究切点，"
    "不是个人患病概率，也不能确诊或排除阿尔茨海默病；研究将 MCI 与 AD 合并为病例，"
    "阈值尚待独立前瞻验证，不能据此开始或停止用药。"
)
