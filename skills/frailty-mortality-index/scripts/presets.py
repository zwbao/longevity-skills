"""All equation constants transcribed from Figure 1c, Vilar Geraldi et al. 2026.

Timing distance: Methods, Physical function tests (8 m minus 2 m).
No inferred intercept, centering, scaling, quartile cutoffs, or baseline hazard.
"""
WEIGHTS = {
    'age': 0.06, 'current_smoking': 0.578, 'mental_sf12_score': -0.008,
    'cci_score': 0.182, 'walking_speed': -1.247,
    'chair_stands_30s': -0.038, 'weight_kg': -0.01, 'hospital_stay_d': 0.053,
}
TIMED_DISTANCE_M = 8 - 2
INPUT_UNITS = {
    'current_smoking': '1', 'mental_sf12_score': 'score', 'cci_score': 'score',
    'walk_trial1_s': 's', 'walk_trial2_s': 's', 'chair_stands_30s': '1',
    'weight_kg': 'kg', 'hospital_stay_d': 'd', 'age': 'a',
}
TARGET_KEYS = {'current_smoking', 'mental_sf12_score', 'walk_trial1_s',
               'walk_trial2_s', 'chair_stands_30s', 'weight_kg'}
BOUNDARY = ('这是观察性研究中图示公式的暂定计算，尚未复现论文的个人FMI数值；'
            '不用于诊断衰弱、估计死亡概率或寿命，也不能据此开始或停止用药。'
            '模型分数变化不等于干预效果，体重项为负不意味着应增重。')
