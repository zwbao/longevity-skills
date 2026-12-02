"""Frozen medRxiv v1 coefficients; Table 2 and Supplementary Table S1, p. 3.

All coefficients are on the pooled within-person IQR scale, NOT per ug/m3.
Concentrations in ng/L are numerically identical to ug/m3.
"""
PM_KEYS = ('pm_day_ng_l', 'pm_mean_ng_l')
PM_RANGE = (0, 1000)  # Input sanity guard, not a fitted/safe exposure range.
AGE_RANGE = (50, 85)  # Abstract / Methods, analytic sample.
IQR = {'pm25': 2.6, 'pm10': 2.8}  # Table 2 footnote; ug/m3 == ng/L.
# (linear coefficient, quadratic coefficient). LPA and SB are linear models.
COEFFICIENTS = {
    'pm25': {'mvpa_difference_min_day': (-4, 1),
             'lpa_difference_min_day': (-8, 0),
             'sedentary_difference_min_day': (6, 0),
             'steps_difference_day': (-580, 97)},
    'pm10': {'mvpa_difference_min_day': (-2, 1),
             'lpa_difference_min_day': (-8, 0),
             'sedentary_difference_min_day': (8, 0),
             'steps_difference_day': (-475, 63)},
}
LABELS = {'mvpa_difference_min_day': '中高强度活动差值（分钟/日）',
          'lpa_difference_min_day': '轻体力活动差值（分钟/日）',
          'sedentary_difference_min_day': '久坐差值（分钟/日）',
          'steps_difference_day': '步数差值（步/日）'}
