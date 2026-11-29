"""Printed coefficients: Wu et al., medRxiv 2026, Results 2.2 / Fig. 4.

These are race × regional WMH interaction slopes, not race main effects.
Methods 4.3 specifies log10(volume in mm³ + 1); Methods 4.4 standardizes
memory within cohort. No cohort scaling of WMH is specified.
"""
TITLE = '区域白质高信号与记忆关联差值'
BOUNDARY = ('这是预印本中的人群横断面关联换算，不是个人记忆、认知下降或痴呆风险预测，'
            '不代表改变白质高信号体积的治疗效果；不能据此开始或停止用药。')
VOLUME_KEYS = ('wmh_volume_ml', 'reference_wmh_volume_ml')
VOLUME_UNIT = 'mL'
VOLUME_RANGE = (0.0, 100.0)  # Broad input sanity bound, not a paper cutoff.
MM3_PER_ML = 1000.0         # Exact geometric unit conversion.
SHIFT_MM3 = 1.0             # Methods 4.3, zero-volume handling.
MODELS = {
    'ehbs_frontal_layer4': {
        'label': 'EHBS：双侧额叶近皮质白质第4层',
        'memory': 'RAVLT 延迟回忆',
        'beta': -0.19, 'ci': (-0.32, -0.06),
    },
    'nacc_parietal_layer3': {
        'label': 'NACC：双侧顶叶深部白质第3层',
        'memory': 'Craft Story 21 延迟回忆',
        'beta': -0.12, 'ci': (-0.22, -0.03),
    },
}
