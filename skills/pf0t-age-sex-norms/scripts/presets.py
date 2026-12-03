"""Bošković et al., GeroScience (2026), Results, PDF p. 8.

PF0T is the original prominence in semitones; ln is natural logarithm.
All model parameters are printed, none fitted or reconstructed here.
"""
import math

TITLE = 'PF0T 声音震颤年龄与性别校正'
BOUNDARY = '边界: 本结果仅将已测得的 PF0T 与研究中的年龄、性别常模比较，不诊断喉部或神经系统疾病，不估算生物年龄、个人衰老速度或治疗效果，不用于开始、停止或调整药物。'
PARAMETERS = {
    'male': (-2.5322, 0.0146, 0.4011),
    'female': (-2.8582, 0.0191, 0.4759),
}
UPPER_REFERENCE_Z = 1.65  # Results p. 8; a descriptive upper reference, not disease probability.
AGE_RANGE = (18, 94)  # Overall observed range; females 20–94.
FEMALE_MIN_AGE = 20
PF0T_RANGE = (0, 24)  # Engineering guard only; zero rejected before log; not a clinical cutoff.
INPUT_UNIT = 'score'  # Schema transport for the numeric semitone-scale PF0T; 1 score = 1 semitone here.
PROTOCOL = 'dysan-sustained-a'


def classify(z):
    return 'above_reference' if z > UPPER_REFERENCE_Z else 'not_above_reference'


def calculate(pf0t, age, sex):
    b0, b1, sd = PARAMETERS[sex]
    log_reference = b0 + b1 * age
    z = (math.log(pf0t) - log_reference) / sd
    return {
        'pf0t_z_score': z,
        'reference_pf0t_semitones': math.exp(log_reference),
        'pf0t_reference_band': classify(z),
    }
