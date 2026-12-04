"""Li et al. 2026, Supplement Table 4, appendix p13 (IPD model only).

Rounded adjusted HRs are used verbatim. No re-estimation or baseline hazard.
"""
TERM_HR = {
    "pta_db_hl": (1.015, 1.010),
    "age": (1.040, 1.109),
    "male": (1.386, 1.722),
    "college": (1.056, 0.937),
    "stroke": (1.573, 1.768),
    "diabetes": (1.404, 1.434),
    "hypertension": (0.989, 1.231),
    "angina": (1.207, 1.649),
    "current_smoker": (1.757, 1.764),
    "past_smoker": (1.099, 1.013),
    "bmi": (0.993, 0.997),
    "noise_exposure": (0.949, 0.935),
    "hearing_aid": (0.905, 0.850),
}
PROFILE_UNITS = {
    "pta_db_hl": "dB HL", "age": "a", "male": "1", "college": "1",
    "stroke": "1", "diabetes": "1", "hypertension": "1", "angina": "1",
    "smoking_status": "1", "bmi": "kg/m^2", "noise_exposure": "1",
    "hearing_aid": "1",
}
# PTA >=20: conservative scope of the secondary hearing-aid analysis (p5).
# Upper PTA/BMI bounds are input sanity limits, not published clinical cutoffs.
PROFILE_RANGES = {k: (0, 1) for k in PROFILE_UNITS}
PROFILE_RANGES.update(pta_db_hl=(20, 120), age=(20, 97),
                      smoking_status=(0, 2), bmi=(10, 80))
INPUT_UNITS = {k: u for k, u in PROFILE_UNITS.items() if k != "male"}
INPUT_UNITS.update({"reference_" + k: u for k, u in PROFILE_UNITS.items()})
INPUT_RANGES = {k: r for k, r in PROFILE_RANGES.items() if k != "male"}
INPUT_RANGES.update({"reference_" + k: r for k, r in PROFILE_RANGES.items()})
DISCRETE = {k for k in PROFILE_UNITS if k not in {"pta_db_hl", "age", "bmi"}}
TARGET_KEYS = {"pta_db_hl", "bmi", "smoking_status", "hearing_aid"}
OUTPUT_KEYS = ("all_cause_hr", "cvd_hr")
