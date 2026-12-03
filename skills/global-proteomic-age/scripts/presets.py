"""Robinson et al., Nature Aging 6, 1437–1451 (2026).

Methods: Proteomic age calculation. Author repository commit
26d72f45574d1ab9778669f1b0dba6754a3215a9,
4_ConventionalClockGeneration.R lines 1558–1575: sum of five ages /5.
No fitted coefficient, risk cutoff, or population SD is used here.
"""

TITLE = 'Global 蛋白组年龄'
CLOCKS = (
    'tanaka_age_years',
    'lehallier_age_years',
    'sathyan_age_years',
    'oh_conventional_age_years',
    'wang_midlife_age_years',
)
N_CLOCKS = 5
INPUT_UNITS = {key: 'a' for key in CLOCKS}
INPUT_UNITS.update(age='a', sex='')
EPIC_AGE_RANGE = (35, 75)  # Methods: eligibility at blood sampling, not a cutoff.
BOUNDARY = (
    '本报告仅合成五项既有蛋白组预测年龄；不计算经队列校正的 Global age gap、'
    '年龄差 z 分数、个人疾病风险或寿命，也不能据此开始或停止用药。'
)
TARGET_NOTE = (
    '目标值仅用于五项预测年龄的数学情景，不是干预效果，也不代表这些年龄可以直接改变。'
    '本研究未提供生活方式变化到个人时钟年龄变化的因果换算。'
)
