"""Printed cutoffs: Xu et al., Aging Cell 25(7), e70617, section 2.6."""
import math

CUTOFFS_MILLIGRAVITY = {"osteoporosis": 34.2, "sarcopenia": 38.8}
INPUT_KEY = "activity_gravity_ratio"
INPUT_UNIT = "1"
# Engineering guard for the overall activity summary, not a clinical range.
INPUT_RANGE = (0, 0.3)
MILLI_PER_UNIT = 1000  # Definition of milli, not an estimated study coefficient.
TITLE = "活动加速度与肌骨研究阈值的比较"
BOUNDARY = "这是观察性研究阈值的数值比较，不是肌少症或骨质疏松诊断、个人患病概率、运动目标或因果获益预测；高于阈值不表示有害或应减少活动，也不能据此开始或停止任何药物。"
LABELS = {"below": "低于印出阈值", "above": "高于印出阈值",
          "at_printed_cutoff": "等于印出阈值（单独显示，不推定研究归组）"}
DISEASES = {"osteoporosis": "骨质疏松", "sarcopenia": "肌少症"}


def evaluate(ratio):
    activity = ratio * MILLI_PER_UNIT
    result = {"activity_milligravity": activity}
    for disease, cutoff in CUTOFFS_MILLIGRAVITY.items():
        equal = math.isclose(activity, cutoff, rel_tol=0, abs_tol=1e-12)
        result[disease + "_cutoff_milligravity"] = cutoff
        result[disease + "_position"] = ("at_printed_cutoff" if equal else
                                         "below" if activity < cutoff else "above")
        result[disease + "_difference_milligravity"] = 0.0 if equal else activity - cutoff
    return result
