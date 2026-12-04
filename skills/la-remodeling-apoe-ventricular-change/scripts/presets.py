"""Frozen printed values; provenance and scope in references/contract.md."""
# Main Table 1, panel B, entire longitudinal sample (not subgroup SDs).
LA_MEAN = 0.0355  # cm/year
LA_SD = 0.0604  # cm/year
# Supplementary Table S1, prospective mixed model, panels A and B.
NONCARRIER = 0.00357
INTERACTION = -0.00858
SLOPE_CI = {0: (0.00147, 0.00567), 1: (-0.00890, -0.00112)}
INPUT_UNITS = {
    'la_first_cm': 'cm', 'la_second_cm': 'cm', 'la_third_cm': 'cm',
    'second_elapsed_years': 'a', 'third_elapsed_years': 'a',
    'apoe4_carrier': '1', 'age': 'a', 'sex': None,
}
TITLE = '左房重塑与脑室年变化关联差'
BOUNDARY = ('预印本，未经同行评审；这是观察性队列关联的标准化对比，不是个人脑室扩大速度、脑龄或痴呆风险预测。'
            '负值不能解释为脑室缩小或APOE ε4有保护作用，不能据此设定左房增大目标、开始或停止药物。')
