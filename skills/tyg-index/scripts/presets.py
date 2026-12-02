"""Simental-Mendía et al., Metab Syndr Relat Disord 6(4), 2008.

Definitions p. 300 prints the divisor inside Ln; Figure 1 p. 302 prints
4.65 on a different scale. Never infer a correction or apply that cutoff.
Input ranges for labs are software plausibility bounds, not clinical ranges.
"""
import math

DIVISOR = 2
REPORTED_CUTOFF = 4.65  # Provenance only; no classification uses this.
INPUTS = {
    "fasting_glucose_mg_dl": ("mg/dL", (20, 700)),
    "fasting_triglycerides_mg_dl": ("mg/dL", (5, 5000)),
    "age_years": ("a", (18, 65)),  # Methods, p. 300.
    "fasting_hours": ("h", (10, 12)),  # Assays, p. 300.
}
BOUNDARY = "本报告仅按原文印出的公式计算数值；公式与切点量级不一致，不能据此判定胰岛素抵抗、估计患病概率或预测寿命，也不能据此开始或停止用药。"
SCENARIO_NOTE = "输入情景只表示替换化验值后的数学变化，不是推荐目标，也不代表胰岛素抵抗改善或治疗效果。"


def tyg_literal(values):
    return math.log(values["fasting_glucose_mg_dl"] * values["fasting_triglycerides_mg_dl"] / DIVISOR)
