"""Definitions: Brendler et al., medRxiv 2026, Methods and construct validity.

Inputs are already standardized condition means; no raw-signal processing.
The ±20 range is a software guard, not a published diagnostic cutoff.
"""
INPUT_UNITS = {f'pupil_{condition}_z': '1' for condition in ('0back', '2back', 'fixation', '1back')}
INPUT_RANGE = (-20, 20)
CONTRASTS = {
    'pupil_2back_minus_0back_z': ('pupil_2back_z', 'pupil_0back_z'),
    'pupil_0back_minus_fixation_z': ('pupil_0back_z', 'pupil_fixation_z'),
    'pupil_1back_minus_0back_z': ('pupil_1back_z', 'pupil_0back_z'),
    'pupil_2back_minus_1back_z': ('pupil_2back_z', 'pupil_1back_z'),
}
BOUNDARY = ('本报告只计算同一次VR任务中已标准化瞳孔均值的差值，不能诊断或排除认知障碍，'
            '不能估计痴呆风险、认知年龄或治疗收益，也不能据此开始、停用或调整药物。')
