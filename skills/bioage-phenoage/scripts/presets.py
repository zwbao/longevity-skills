"""Constants transcribed from BioAge b1f9fc02, R/phenoage_calc.R orig=TRUE.

CRP preprocessing: data-raw/nhanes_all.R, lines 418 and 850.
No models are fitted and no constants are inferred from outputs.
"""
WEIGHTS = {
    "albumin_g_l": -0.03359355,
    "creatinine_umol_l": 0.009506491,
    "glucose_mmol_l": 0.1953192,
    "crp_mg_dl": 0.09536762,
    "lymphocyte_pct": -0.01199984,
    "mcv_fl": 0.02676401,
    "rdw_pct": 0.3306156,
    "alp_u_l": 0.001868778,
    "wbc_10e3_ul": 0.05542406,
    "age": 0.08035356,
}
UNITS = {
    "albumin_g_l": "g/L", "creatinine_umol_l": "umol/L",
    "glucose_mmol_l": "mmol/L", "crp_mg_dl": "mg/dL",
    "lymphocyte_pct": "%", "mcv_fl": "fL", "rdw_pct": "%",
    "alp_u_l": "U/L", "wbc_10e3_ul": "10^3/uL",
}
INTERCEPT = -19.90667
HAZARD_NUMERATOR = 1.51714
HAZARD_DENOMINATOR = 0.007692696
AGE_SCALE = 0.0055305
AGE_SLOPE = 0.090165
AGE_INTERCEPT = 141.50225
TITLE = "BioAge 九项血检表型年龄"
BOUNDARY = "这是血检模型读数，不是衰老速度、诊断或个人寿命预测；目标情景不代表干预效果，不能据此开始、停止或调整药物。"
