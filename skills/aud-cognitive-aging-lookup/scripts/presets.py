"""Hartz et al. 2026, Table 3. No fitted or reconstructed constants."""
TITLE = '终生 AUD 史与认知老化等效年数'
BOUNDARY = '这是预印本中的人群关联查表，不是个人脑龄、认知诊断或痴呆概率；不能预测减少饮酒后的改善，不据此开始、停止或调整药物。'
INPUT_SPECS = {'lifetime_aud': ('1', (0, 1)), 'age': ('a', (45, 75))}
# Baseline Age: Estimated cognitive aging equivalent to AUD [95% CI].
TABLE_3 = {
    45: (0.5, -5.9, 6.9),
    50: (2.7, -3.2, 8.6),
    55: (4.9, -1.4, 11.2),
    60: (7.1, -0.5, 14.7),
    65: (9.3, 0.0, 18.7),
    70: (11.5, 0.2, 22.9),
    75: (13.8, 0.2, 27.3),
}


def lookup(age, lifetime_aud):
    if age not in TABLE_3 or lifetime_aud not in (0, 1):
        raise ValueError('Only printed ages and binary lifetime AUD status are supported.')
    estimate, lower, upper = TABLE_3[age] if lifetime_aud else (0, None, None)
    return {'age_years': age, 'lifetime_aud': lifetime_aud,
            'equivalent_years': estimate, 'ci_lower_years': lower, 'ci_upper_years': upper}
