"""Justice et al., EBioMedicine 130 (2026), Appendix 2, equation 1.

Coefficients are transcribed as printed, without refitting or correction.
"""
SCORE_KEY = 'vacs_cci_score'
SCORE_CENTER = 30
SURVIVAL_COEFFICIENTS = (82.48, -1.879, -0.07957, -0.00001319, 0.000056)
# Operational restriction: min/max printed median scores in Table 2 and
# Appendix 3. This is NOT a published clinical cutoff or the score's full
# theoretical range (0–100). Avoid extrapolating a quartic that turns upward.
SCORE_RANGE = (10.3, 54.8)
AGE_RANGE = (30, 90)
INPUT_UNITS = {SCORE_KEY: 'score', 'age': 'a', 'sex': None}
BOUNDARY = ('这是美国退伍军人就诊队列的观察性模型近似，不是个人寿命或确定结局；'
            '未在中国普通人群完成外部验证，不能据此开始或停止药物、筛查或治疗。')


def survival_percent(score):
    """Unclipped published polynomial, in percentage points."""
    x = score - SCORE_CENTER
    result = 0.0
    for coefficient in reversed(SURVIVAL_COEFFICIENTS):
        result = result * x + coefficient
    return result


def sensitivity(score):
    """Analytic slope of that same polynomial: percentage points / score."""
    x = score - SCORE_CENTER
    return sum(i * c * x ** (i - 1)
               for i, c in enumerate(SURVIVAL_COEFFICIENTS) if i)
