"""Printed constants: Yang et al., GeroScience 2026, Supplementary Fig. S1.

HU ranges and protocol come from Methods, Lumbar skeletal muscles measured by
CT scan. These are exploratory reference means, not diagnostic cutoffs.
"""
ALERTS = {
    'female': {'smd_hu': 17.22, 'nama_tama_pct': 26.53},
    'male': {'smd_hu': 23.18, 'nama_tama_pct': 36.53},
}
UNITS = {'smd_hu': 'HU', 'nama_tama_pct': '%'}
MIN_AGE = 65
SLICE_THICKNESS_MM = 5
CFS_REFERENCE_MIN = 6
COHORT = {'total': 121, 'female': 65, 'male': 56}
SMD_RANGE = (-29, 150)
NAMA_HU_RANGE = (30, 150)
LAMA_HU_RANGE = (-29, 29)
IMAT_HU_RANGE = (-190, -30)
BOUNDARY = ('这是单中心横断面研究的探索性预警线对照，不是衰弱或肌少症诊断、个人患病概率或未来风险预测；'
            '高于预警线不能排除衰弱，低于预警线不能证明因果关系，不能据此开始、停止或调整药物。')
