"""Aydogdu et al., medRxiv 2026; DOI 10.64898/2026.06.05.26354974.

Methods: Age Deviation and Age Acceleration; High-Error Patient Analysis.
Confirmed in upstream 03_age_acceleration.py, run_high_error_analysis,
commit f250091777f073ee0056e756c45b0f6e6f47739e.
"""

HIGH_ERROR_THRESHOLD_YEARS = 15
INPUT_UNITS = {"raw_ecg_age_years": "a", "age": "a"}
# Input-error guards, not published model calibration or clinical cutoffs.
INPUT_RANGES = {"raw_ecg_age_years": (-50, 150), "age": (0, 120)}
BOUNDARY = (
    "这是预印本的研究性年龄偏差读出，不是心血管疾病诊断、个人死亡风险或治疗目标；"
    "负偏差不等于更健康，未超过界值不排除疾病，不能据此开始或停用药物。"
)


def calculate(raw_ecg_age_years, age):
    deviation = raw_ecg_age_years - age
    absolute = abs(deviation)
    return {
        "age_deviation_years": deviation,
        "absolute_age_deviation_years": absolute,
        "deviation_group": (
            "high_deviation" if absolute > HIGH_ERROR_THRESHOLD_YEARS
            else "not_above_threshold"
        ),
    }
