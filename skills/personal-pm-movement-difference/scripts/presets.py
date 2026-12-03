"""Frozen medRxiv v1 Table 2 and Supplementary Table S1 (p. 3).

All coefficients below are on the sample IQR scale, including squared terms.
Numeric ng/L equals µg/m³ exactly; no fitted or reconstructed constants.
"""
TITLE = '个人颗粒物暴露与次日活动差值'
BOUNDARY = '预印本，未经同行评审；结果仅为观察性模型关联，不是个人次日活动预测、因果效应或运动处方，不能据此开始或停止用药。'
INPUT_KEYS = ('daily_pm_ng_l', 'usual_pm_ng_l')
INPUT_UNIT = 'ng/L'
INPUT_RANGE = (0, 1000)  # Input plausibility check, not a validated model domain.
IQR = {'pm25': 2.6, 'pm10': 2.8}  # Results and Table 2 footnote, µg/m³.
COEFFICIENTS = {
    'pm25': {'mvpa_difference_min': (-4, 1), 'lpa_difference_min': (-8, 0),
             'sedentary_difference_min': (6, 0), 'step_difference': (-580, 97)},
    'pm10': {'mvpa_difference_min': (-2, 1), 'lpa_difference_min': (-8, 0),
             'sedentary_difference_min': (8, 0), 'step_difference': (-475, 63)},
}
LABELS = {'mvpa_difference_min': '中高强度活动', 'lpa_difference_min': '轻体力活动',
          'sedentary_difference_min': '久坐', 'step_difference': '步数'}
