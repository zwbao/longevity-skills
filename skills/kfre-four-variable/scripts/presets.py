"""Tangri et al., JAMA 2016, eAppendix 2, PDF page 9.

Only the bold preferred four-variable equations: original for North America,
regionally calibrated original for non-North America. No fitted constants.
"""
import math

INPUTS = {
    "age": ("a", (18, 120)),
    "egfr_ml_min_1_73m2": ("mL/min/1.73m²", (0.01, 60)),
    "uacr_mg_g": ("mg/g", (0.01, 30000)),
}
COEFFICIENTS = {"age": -0.2201, "male": 0.2467,
                "egfr_ml_min_1_73m2": -0.5567, "uacr_mg_g": 0.4510}
CENTERS = {"age": 7.036, "male": 0.5642,
           "egfr_ml_min_1_73m2": 7.222, "uacr_mg_g": 5.137}
SCALES = {"age": 10, "egfr_ml_min_1_73m2": 5}
SURVIVAL = {"north-america": {2: 0.9750, 5: 0.9240},
            "non-north-america": {2: 0.9832, 5: 0.9365}}
REGION_LABELS = {"north-america": "北美：原始四变量方程",
                 "non-north-america": "非北美：地区校准后的原始四变量方程"}
BOUNDARY = ("本报告是成人已确诊 CKD G3–G5、尚未透析或肾移植者的模型估计；"
            "不诊断慢性肾病，不预测寿命或开始透析的时间，不能据此开始或停止用药。")
SCENARIO_NOTE = ("情景只替换输入并保持年龄、性别和地区不变，是模型数值比较，不是干预效果；"
                 "不表示改变某项化验就能获得相应风险下降，也不推荐自行设定治疗目标。")


def linear_predictor(values):
    transformed = dict(values)
    for key, scale in SCALES.items():
        transformed[key] /= scale
    transformed["uacr_mg_g"] = math.log(values["uacr_mg_g"])
    return sum(COEFFICIENTS[key] * (transformed[key] - CENTERS[key]) for key in COEFFICIENTS)


def risks(values, region):
    hazard_multiplier = math.exp(linear_predictor(values))
    return {f"kidney_failure_{years}y_pct":
            -100 * math.expm1(math.log(survival) * hazard_multiplier)
            for years, survival in SURVIVAL[region].items()}
