"""Simental-Mendía et al. 2008, p.300 Definitions; no inferred correction."""
import math

INPUTS = {
    "fasting_glucose_mg_dl": ("mg/dL", (10, 1500)),
    "triglycerides_mg_dl": ("mg/dL", (5, 10000)),
}
DIVISOR = 2  # Inside ln, exactly as printed in Definitions, p.300.
PUBLISHED_CUTOFF = 4.65  # Fig.1 p.302; documentation ONLY, never applied.
POPULATION_AGE = (18, 65)
INTERPRETATION_STATUS = "scale_unresolved_no_classification"
BOUNDARY = "本报告只给出原文公式的连续指数；公式与切点尺度尚未核准，不能据此诊断或排除胰岛素抵抗、推算个人患病概率，也不能据此开始或停止用药。"
SCENARIO_NOTE = "情景值只表示两项输入变化时公式的数学结果，不是治疗目标、干预效果或患病风险变化；数值越低不代表越健康。"


def tyg(values):
    return math.log(values["triglycerides_mg_dl"] * values["fasting_glucose_mg_dl"] / DIVISOR)
