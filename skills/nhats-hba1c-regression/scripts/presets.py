"""Frozen printed beta columns: Table 5 p.8 and Appendix Table 8 p.15.
CC BY 4.0, Iregbu et al. (2026), DOI 10.1007/s11357-026-02388-4.
Reference-category zeros follow the printed reference coding, not imputation.
"""
TITLE = "NHATS 老年糖尿病 HbA1c 关联模型"
BOUNDARY = "这是横断面关联模型的暂定研究读出，不是实测 HbA1c、诊断或个人血糖目标；假设情景不是干预效果，不能据此开始或停止药物。"
TARGET_NOTE = "假设情景不是干预效果，也不是行动建议。焦虑或共病的负系数不意味着增加焦虑或疾病有益；更低的估计值不代表健康更好。"
INTERCEPTS = (7.19, 7.25)
AGE_CUTS = (75, 85)
SCREEN_THRESHOLD = 3
OUTPUT_KEYS = ("hba1c_table5_pct", "hba1c_table8_pct")
COEFFICIENTS = {'homebound_full': (-0.01, 0.08), 'homebound_semi': (0.1, 0.08), 'age75': (-0.03, -0.11), 'age85': (-0.25, -0.31), 'sex': (0.07, 0.16), 'race_black': (0.14, 0.11), 'race_hispanic': (0.11, 0.07), 'race_other': (0.15, 0.06), 'partnered': (-0.05, -0.07), 'ssi': (0.3, 0.18), 'medicaid': (0.24, 0.24), 'network_ge2': (-0.02, 0.03), 'lives_with_others': (-0.02, -0.06), 'cohesion_score': (-0.04, -0.05), 'adl_help_count': (0.04, 0.05), 'comorbidity_count': (-0.08, -0.09), 'depression': (0.62, 0.48), 'anxiety': (-0.43, -0.27), 'food_stamps': (-0.51, -0.38), 'housing_insecurity': (-0.24, 0.21), 'utility_needs': (0.05, -0.29), 'medical_bill_difficulty': (0.24, 0.35)}
INPUT_UNITS = {'homebound_code': '1', 'race_code': '1', 'partnered': '1', 'ssi': '1', 'medicaid': '1', 'network_ge2': '1', 'lives_with_others': '1', 'cohesion_score': 'score', 'adl_help_count': '1', 'comorbidity_count': '1', 'phq2_score': 'score', 'gad2_score': 'score', 'food_stamps': '1', 'housing_insecurity': '1', 'utility_needs': '1', 'medical_bill_difficulty': '1', 'age': 'a', 'sex': '1', 'eligible': '1'}
