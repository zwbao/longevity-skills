"""Frozen cutpoints: Banack et al. 2026, Table 1 and Supplementary Table S1."""
from decimal import Decimal

INPUT_UNITS = {'d3cr_muscle_mass_kg': 'kg', 'body_weight_kg': 'kg'}
ABSOLUTE_CUTS = (Decimal('15.6'), Decimal('18.8'))  # Table S1, kg
RELATIVE_CUTS = (Decimal('0.231'), Decimal('0.277'))  # Table 1, kg/kg
POPULATION_AGES = (74.9, 101.5)  # Results, study population
BOUNDARY = '本结果仅将 D3Cr 稀释法肌肉量放入该研究的三分位组，不是肌少症诊断、个人功能受限概率或干预获益预测；不能据此开始或停止药物。'
