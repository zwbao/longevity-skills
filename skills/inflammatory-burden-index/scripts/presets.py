"""Printed method constants; see references/contract.md for exact locators."""

# Methods: Inflammatory burden index (IBI); FIRE-AI input labels.
BIOMARKERS = [
    ("crp_mg_l", "C反应蛋白", "mg/L"),
    ("neutrophils_10e9_l", "中性粒细胞计数", "10^9/L"),
    ("lymphocytes_10e9_l", "淋巴细胞计数", "10^9/L"),
]
# Results: Associations ...; Supplementary Information Fig. S3D and S4C/D.
IBI_THRESHOLD = 1.496
# Methods: DunedinPACE (derivation data, not a clinical eligibility cutoff).
DERIVATION_MIN_AGE = 50
TITLE = "炎症负担指数（IBI）探索性报告"
THRESHOLD_NOTE = "单位尺度尚未核实：正文和作者网页标注 CRP 为 mg/L，本报告照此计算；但论文的 IBI 群体汇总存在不一致，无法核实推导切点时实际使用的单位。分组只是按印刷定义复述，不能视为已经验证的个人判定；不要自行把切点乘除10。"
BOUNDARY = "IBI 及其分层仅用于探索性描述，不能诊断衰弱、推算生物年龄或个人衰老速度，也不能据此决定开始、停止或调整药物。"
SCENARIO_NOTE = "目标情景只把你指定的化验值代入同一公式，不是推荐目标或干预效果预测；不能把降低 IBI 等同于延缓衰老，也不能据此追求降低中性粒细胞或提高淋巴细胞。"
