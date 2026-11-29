"""Six ratios defined in Methods, cPLA2-related lipid ratio panel (2026).

Inputs are already tissue-weight AND internal-standard normalised signals.
There are no fitted constants, clinical thresholds or reference distributions.
"""
TITLE = "尸检脑组织 cPLA2 相关脂质比值"
BOUNDARY = "本报告仅描述尸检背外侧前额叶皮层样本的归一化脂质信号比值，不是活体脑检测、认知预测或痴呆诊断，不能据此开始或停用药物或补充剂。"
INPUT_UNIT = "score"  # Software label for laboratory-normalised signal, not cognition.
INPUT_RANGE = (0, 1e12)  # Numerical guard only; not a published physiological range.
LIPIDS = ("aa", "epa", "dha", "dpa", "txb2", "ltb4", "lxa4")
INPUT_KEYS = tuple(f"{lipid}_normalized_score" for lipid in LIPIDS)
DENOMINATOR = INPUT_KEYS[0]
RATIOS = tuple((f"{lipid}_aa_ratio", f"{lipid}_normalized_score") for lipid in LIPIDS[1:])
SPECIMEN = "postmortem-dlpfc"
NORMALIZATION = "tissue-weight-and-internal-standard"
