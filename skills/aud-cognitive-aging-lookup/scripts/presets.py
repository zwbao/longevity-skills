"""Frozen numeric facts: Hartz et al., medRxiv 2026, Table 3 (PDF p. 8).

This is a table lookup, not a reconstructed mixed-effects regression.
"""
TITLE = "终生 AUD 史与认知老化等效年数查表"
BOUNDARY = "本结果只是预印本人群模型的查表参考，不是个人脑龄、认知下降速度、痴呆诊断或风险预测，也不能推算减少饮酒后的恢复年数；不能据此开始或停止药物。"
AGE_UNIT = "a"
AUD_UNIT = "1"
AGE_RANGE = (45, 75)  # Table coverage, not the full cohort's age range.
AUD_RANGE = (0, 1)  # Encoding only: 1 confirmed lifetime history; 0 confirmed absent.
TABLE_3 = {
    45: (0.5, -5.9, 6.9),
    50: (2.7, -3.2, 8.6),
    55: (4.9, -1.4, 11.2),
    60: (7.1, -0.5, 14.7),
    65: (9.3, 0.0, 18.7),
    70: (11.5, 0.2, 22.9),
    75: (13.8, 0.2, 27.3),
}


def evaluate(age, lifetime_aud):
    """Return exact printed rows, or the two enclosing rows without interpolation."""
    if not AGE_RANGE[0] <= age <= AGE_RANGE[1] or lifetime_aud not in (0, 1):
        raise ValueError("Outside the lookup contract")
    result = {"age_years": age, "lifetime_aud": lifetime_aud,
              "match_status": "no_lifetime_aud"}
    for side in ("lower", "upper"):
        result.update({f"reference_age_{side}": None,
                       f"equivalent_years_at_{side}_age": None,
                       f"ci_lower_at_{side}_age": None,
                       f"ci_upper_at_{side}_age": None})
    if lifetime_aud == 0:
        return result
    low = max(a for a in TABLE_3 if a <= age)
    high = min(a for a in TABLE_3 if a >= age)
    result["match_status"] = "exact" if low == high else "adjacent"
    for side, reference in (("lower", low), ("upper", high)):
        estimate, ci_low, ci_high = TABLE_3[reference]
        result.update({f"reference_age_{side}": reference,
                       f"equivalent_years_at_{side}_age": estimate,
                       f"ci_lower_at_{side}_age": ci_low,
                       f"ci_upper_at_{side}_age": ci_high})
    return result
