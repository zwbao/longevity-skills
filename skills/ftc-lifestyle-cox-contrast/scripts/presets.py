"""Tynkkynen et al., GeroScience 2026, S12 Model 8 and Supplementary methods.

No fitted constants are inferred. HRs are used at their printed precision.
Activity response codes and MET weights are the 1990 questionnaire encoding.
"""
TITLE = '芬兰双生子队列生活方式条件危险比'
BOUNDARY = ('这是芬兰双生子观察性队列的条件关联，比较时假定年龄时间尺度和家庭随机效应相同；'
            '不是个人死亡概率、寿命预测或改变生活方式的因果效果，不能据此开始或停止用药。')
HR = {'female': 0.678, 'ltpa_met_h_week': 0.968, 'bmi_kg_m2': 1.032,
      'alcohol_g_day': 1.010, 'education_years': 0.967}
SMOKING_HR = (1.000, 1.265, 1.297, 1.693, 2.166, 3.392)
SMOKING_NAMES = ('从未吸烟', '偶尔吸烟', '既往吸烟', '轻度吸烟（1–9支/日）',
                 '中度吸烟（10–19支/日）', '重度吸烟（≥20支/日）')
ACTIVITY_MET = {'walking_h_week': 4, 'brisk_walking_h_week': 6,
                'jogging_h_week': 10, 'running_h_week': 13}
ACTIVITY_CODES = (0, 0.25, 0.75, 2.5, 4)
EDUCATION_CODES = (3, 6, 7, 9, 10, 12, 13, 16)
INPUT_UNITS = {**{key: 'h' for key in ACTIVITY_MET}, 'bmi_kg_m2': 'kg/m^2',
               'alcohol_g_day': 'g/d', 'education_years': 'a', 'smoking_category': 'score'}
MODIFIABLE = (*ACTIVITY_MET, 'bmi_kg_m2', 'alcohol_g_day', 'smoking_category')
SCENARIO_NOTE = ('目标只是替换模型输入的情景计算，不是干预获益预测。既往吸烟与从未吸烟不同；'
                 '戒烟后不能立刻获得既往吸烟组的平均危险比。性别、教育经历和参照资料不作为目标。'
                 '模型中的线性关系不用于寻找最低BMI或最高活动量。')
