"""Published parameters; tuple order is x0, t0 (years), beta, alpha.

Table I, medRxiv v2 (2026-06-16). Full precision is transcribed from saved
outputs of analysis.ipynb cells 42 and 43 (zero-based), repository commit
152fb7ec4b92f7a628c38a7b6141df5c8a8a4a18; no refitting or derived constants.
"""
TITLE = '主动脉形态的年龄校正偏离值'
BOUNDARY = ('预印本，未经同行评审；结果仅表示影像形态相对参考人群的统计偏离，'
            '不是夹层诊断、未来患病概率或手术指征，不能据此开始或停止药物。')
INPUT_UNITS = {'aortic_area_ratio': '1', 'aortic_curvature_ratio': '1', 'age': 'a'}
PARAMETERS = {
    'female_child': (0.180975475870319, 2.5885906115230073,
                     0.03565319125262242, 0.0005180250071807234),
    'female_adult': (0.4738615703893748, -18.17414373807722,
                     0.006380673782015899, 0.00020008985416206752),
    'male_child': (0.08115086492783619, -0.3895614610049931,
                   0.0391789945724734, 0.0003174627338764842),
    'male_adult': (0.5539485644788646, 7.067219104575396,
                   0.011019899732495486, 0.0004672321353000315),
    'shape': (0.634593353845416, -12.198614353219774,
              0.005381811886641603, 0.0005087419979475136),
}
AGE_CUTOFF = 19  # Section III.A.1 / Figure 3; adult includes age 19.
SIGNIFICANCE = 0.05  # Section II.E, two-sided univariate / joint chi-square.
SEX_CODES = {'female': 'female', 'f': 'female', '女': 'female',
             'male': 'male', 'm': 'male', '男': 'male'}

