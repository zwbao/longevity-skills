"""Hyvärinen et al., 2026, Methods / Exposure; no fitted constants."""
TITLE = '常速步行标定的相对活动强度切点'
ABSOLUTE_CUTPOINT = 142.0  # J/kg/min, net PAEE (2 MET above basal metabolism)
REFERENCE_WALK_PAEE = 187.0  # J/kg/min, printed cohort mean; fixed scaling anchor
INPUT_UNITS = {'walking_paee_j_kg_min': 'J/kg/min'}
BOUNDARY = ('边界：这是研究中的活动强度标定，不是运动处方；不能据此预测个人功能衰退、'
            '证明运动的因果收益，或决定开始、停止任何药物。')
