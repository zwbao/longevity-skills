"""Bittner et al., EBioMedicine 130 (2026) 106390.

Results: Prognostic value of amyloid PET and plasma pTau217 in ADAD;
Figure 4d. Concentrations are untransformed pg/mL, second-generation assay.
"""
PTAU_KEY = 'ptau217_pg_ml'
PTAU_UNIT = 'pg/mL'
# Engineering input guard, not a diagnostic or assay measurement interval.
PTAU_RANGE = (0, 1000)
TERTILE_CUTOFFS = (0.258, 0.476)
UPPER_COHORT_N = 52
UPPER_COHORT_FIVE_YEAR_PCT = 53.8
CONTEXT_KEYS = ('psen1_e280a_carrier', 'cognitively_unimpaired',
                'colombian_kindred_member', 'roche_second_generation_assay')
LABELS = {'lower': '低三分位区间', 'middle': '中三分位区间', 'upper': '高三分位区间'}
BOUNDARY = ('本报告只比较论文队列的三分位区间，不作诊断；队列进展率不是你的个人发病概率。'
            '不能外推到其他突变、普通人群、已认知受损者或其他检测方法，也不能据此开始或停止用药。')
