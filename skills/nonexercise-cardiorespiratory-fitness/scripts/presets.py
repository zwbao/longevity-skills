"""Jurca et al., AJPM 2005, Table 5 NASA and Figure 1, pp189–190."""
TITLE = '非运动测试心肺适能估算'
COEFFICIENTS = {'intercept': 18.07, 'sex': 2.77, 'age': -0.10,
                'bmi_kg_m2': -0.17, 'resting_hr_per_min': -0.03}
ACTIVITY_SCORES = {1: 0.00, 2: 0.32, 3: 1.06, 4: 1.76, 5: 3.03}
MET_TO_VO2 = 3.5  # pp185–186 and Table 5 footnote.
INPUT_UNITS = {'bmi_kg_m2': 'kg/m^2', 'resting_hr_per_min': '/min',
               'activity_level': 'score', 'age': 'a', 'sex': ''}
ACTIVITY_DESCRIPTIONS = {
    1: '除通常日常活动外，不活动或很少活动。',
    2: '每周至少5天参加低强度活动，每次至少10分钟，呼吸和心率略有增加。',
    3: '以舒适节奏快走、慢跑、跑步、骑车、游泳或类似强度活动，每周20至60分钟。',
    4: '类似有氧活动，每周1至3小时。',
    5: '类似有氧活动，每周超过3小时。',
}
TARGET_NOTE = '目标情景只是保持其他输入不变的方程重算，不是运动或减重处方，也不表示改变输入必然带来相同的真实心肺适能变化。活动等级是离散档位，不能按连续斜率解释。'
BOUNDARY = '这是横断面非运动测试回归估计，不是实测最大摄氧量，不能替代运动负荷试验、诊断或个人寿命预测；不能据此开始、停止或调整药物。'
