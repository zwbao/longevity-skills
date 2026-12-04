"""Frozen cutoffs: Table 1 and Supplementary Table S1, DOI 10.1093/gerona/glag200."""
from decimal import Decimal
INPUT_UNITS = {'d3cr_muscle_mass_kg': 'kg', 'body_weight_kg': 'kg'}
ABSOLUTE_CUTPOINTS = (Decimal('15.6'), Decimal('18.8'))
RELATIVE_CUTPOINTS = (Decimal('0.231'), Decimal('0.277'))
AGE_RANGE = (74.9, 101.5)
TITLE = 'D3Cr 肌量三分位分档'
BOUNDARY = '本结果仅按 WHI 高龄绝经后女性队列的界值分档，不是肌少症诊断、个人功能受限概率或干预获益预测；不能据此开始或停止药物。'
SCENARIO_NOTE = '情景仅显示测量值改变后的算术比值和分档，不是因果预测或增肌、减重目标；体重下降本身也会提高比值。'
