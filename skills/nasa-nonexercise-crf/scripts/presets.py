"""Printed NASA constants: Jurca et al., AJPM 2005, Table 5 and Figure 1."""
COEFFICIENTS = {
    'intercept': 18.07, 'sex': 2.77, 'age': -0.10,
    'bmi_kg_m2': -0.17, 'resting_hr_bpm': -0.03,
}
ACTIVITY_SCORES = {1: 0.00, 2: 0.32, 3: 1.06, 4: 1.76, 5: 3.03}
MET_TO_VO2 = 3.5  # pp.185–186, Table 5 footnote
INPUT_UNITS = {'bmi_kg_m2': 'kg/m^2', 'resting_hr_bpm': '/min',
               'activity_level': '1', 'age': 'a'}
ACTIVITY_TEXT = {
    1: '除日常生活外基本不活动或活动很少。',
    2: '每周至少5天参加轻度用力、使呼吸和心率略增的活动，每次至少10分钟。',
    3: '以舒适速度进行快走、慢跑、跑步、骑车、游泳或类似用力程度的有氧活动，每周20–60分钟。',
    4: '上述有氧活动每周1–3小时。',
    5: '上述有氧活动每周超过3小时。',
}
BOUNDARY = ('这是横断面非运动模型的心肺适能估计，不能替代运动心肺测试、诊断或个人死亡风险评估；'
            '目标情景只是公式重算，不代表真实训练收益或用药效果，不能据此开始或停用药物。')
SCENARIO_NOTE = ('仅显示公式对输入的数学敏感度；年龄和性别不是干预目标，'
                 '活动等级是分类变量，静息心率下降不等于体能改善。研究未验证个体随时间的变化。')
