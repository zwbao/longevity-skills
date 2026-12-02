"""Ward et al. 2026, DOI 10.64898/2026.09.08.26362504, main Table 3.

Thresholds are printed to three decimals; no fitted or reconstructed constants.
Model identifiers below are local labels for the exact printed configurations.
"""

PRS_KEY = "prs_z"
PRS_UNIT = "1"
MODELS = {
    "AMR": {"id": "bellenguez-2022-ldpred2-nonsparse-p0.018-h2-0.05",
            "label": "混合美洲祖源", "source": "Bellenguez et al., 2022",
            "algorithm": "LDpred2 non-sparse", "parameters": "p=0.018; h²=0.05",
            "threshold": 0.543, "cases": 11, "controls": 1},
    "AFR": {"id": "bellenguez-2022-lassosum-s0.9-lambda0.00162",
            "label": "非洲祖源", "source": "Bellenguez et al., 2022",
            "algorithm": "Lassosum", "parameters": "s=0.9; λ=0.00162",
            "threshold": 0.485, "cases": 12, "controls": 0},
    "EAS": {"id": "kunkle-2019-lassosum-s1-lambda0.00264",
            "label": "东亚祖源", "source": "Kunkle et al., 2019",
            "algorithm": "Lassosum", "parameters": "s=1; λ=0.00264",
            "threshold": 0.398, "cases": 12, "controls": 1},
    "EUR": {"id": "kunkle-2019-lassosum-s0.9-lambda0.00264",
            "label": "欧洲祖源", "source": "Kunkle et al., 2019",
            "algorithm": "Lassosum", "parameters": "s=0.9; λ=0.00264",
            "threshold": 0.619, "cases": 42, "controls": 0},
}

BOUNDARY = (
    "预印本，未经同行评审；仅对照论文模型及同一参考标准化口径下的 PRS 阈值，"
    "不是阿尔茨海默病诊断、个人患病概率或未来发病预测。未达到阈值不能解释为低风险；"
    "达到阈值也不等于已经患病或必然发病。不能据此开始、停止或调整任何药物。"
)
