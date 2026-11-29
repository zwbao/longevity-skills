"""Jurca et al., AJPM 2005, Table 5 (p.189), Figure 1 (p.190).

Coefficients are used as printed, without recalibration. Levels are 1–5;
Level 1 is the reference category, not a missing observation.
"""
INPUT_UNITS = {'bmi_kg_m2': 'kg/m^2', 'resting_hr_bpm': '/min',
               'activity_level': 'score', 'age': 'a', 'sex': '1'}
MODELS = {
    'nasa': {'intercept': 18.07, 'sex': 2.77, 'age': -0.10,
             'bmi_kg_m2': -0.17, 'resting_hr_bpm': -0.03,
             'activity': (0.00, 0.32, 1.06, 1.76, 3.03)},
    'acls': {'intercept': 18.81, 'sex': 2.49, 'age': -0.08,
             'bmi_kg_m2': -0.17, 'resting_hr_bpm': -0.05,
             'activity': (0.00, 0.81, 1.17, 2.16, 3.05)},
    'adnfs': {'intercept': 21.41, 'sex': 2.78, 'age': -0.11,
              'bmi_kg_m2': -0.17, 'resting_hr_bpm': -0.05,
              'activity': (0.00, 0.35, 0.29, 0.64, 1.21)},
}
MET_TO_VO2 = 3.5  # p.186 and Table 5 footnote
# Figure 1 worksheet for NASA; Table 1 for ACLS and ADNFS.
ACTIVITY_DESCRIPTIONS = {
    'nasa': (
        '除日常生活外，基本不活动或很少活动。',
        '每周至少5天做低强度活动，每次至少10分钟，呼吸和心率略有增加。',
        '快走、慢跑、骑车、游泳等有氧活动或相当强度活动，每周20–60分钟。',
        '相当强度的有氧活动每周1–3小时。',
        '相当强度的有氧活动每周超过3小时。',
    ),
    'acls': (
        '没有活动。',
        '参加步行、慢跑、跑步以外的运动或休闲体力活动。',
        '步行、慢跑或跑步每周至多10英里。',
        '步行、慢跑或跑步每周10–20英里。',
        '步行、慢跑或跑步每周超过20英里。',
    ),
    'adnfs': (
        '过去4周至少中等强度活动0–4次。',
        '过去4周至少中等强度活动5–11次。',
        '过去4周中等强度活动至少12次。',
        '过去4周混合中等及高强度活动至少12次。',
        '过去4周高强度活动至少12次。',
    ),
}
TITLE = '非运动测试心肺适能估计'
BOUNDARY = ('这是横断面回归模型的心肺适能估计，不是运动试验实测值；'
            '不能据此诊断疾病、判断运动安全、预测个人寿命或决定开始或停止用药。'
            '目标情景仅表示公式变化，不代表改变输入就能获得相同的真实收益。')
VALIDATION_NOTE = ('暂定：论文第191页示例印为9.02 MET，但表5和图1的原始系数无法复现；'
                   '本实现保留印出的系数，尚无已复现的完整个人示例。')
