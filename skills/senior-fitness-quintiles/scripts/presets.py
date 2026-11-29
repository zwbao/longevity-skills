"""Raw observed ranges: Supplement 1, eTable 3, PDF pages 38–39.

Each list is Q1 through Q5, inclusive endpoints. Preserve gaps and observed
extrema. Do not turn the endpoints into exhaustive clinical thresholds.
"""
TITLE = '老年体能性别分组对照'
BOUNDARY = '本报告只将标准化体能成绩与论文中相同性别的原始成绩区间对照，不诊断衰弱，不计算个人死亡概率、寿命或训练收益，也不给出运动或用药处方。'
METRICS = {
    'step_2min_count': {'label': '2 分钟原地踏步', 'unit': '1'},
    'arm_curl_count': {'label': '30 秒手臂弯举', 'unit': '1'},
    'chair_stand_count': {'label': '30 秒椅子起立', 'unit': '1'},
    'back_scratch_cm': {'label': '背后抓手', 'unit': 'cm'},
    'chair_reach_cm': {'label': '椅坐体前屈', 'unit': 'cm'},
    'one_leg_s': {'label': '睁眼单脚站立', 'unit': 's'},
    'up_go_s': {'label': '8 英尺起立行走', 'unit': 's'},
}
TABLE3 = {
    'male': {
        'step_2min_count': [(0,69),(70,86),(87,97),(98,108),(109,190)],
        'arm_curl_count': [(0,13),(14,16),(17,19),(20,22),(23,36)],
        'chair_stand_count': [(0,11),(12,13),(14,16),(17,19),(20,33)],
        'back_scratch_cm': [(-50,-25),(-24.5,-15.1),(-15,-7.1),(-7,2),(2.2,30)],
        'chair_reach_cm': [(-30,-7),(-6.9,0),(0.1,3.9),(4,10.6),(10.7,32.3)],
        'one_leg_s': [(0,4.10),(4.12,9.50),(9.56,20.90),(21,29.82),(30,30)],
        'up_go_s': [(8.81,22),(7.20,8.80),(6.20,7.19),(5.30,6.19),(3.70,5.29)],
    },
    'female': {
        'step_2min_count': [(0,65),(66,83),(84,95),(96,106),(107,190)],
        'arm_curl_count': [(0,13),(14,16),(17,18),(19,22),(23,36)],
        'chair_stand_count': [(0,10),(11,13),(14,15),(16,18),(19,33)],
        'back_scratch_cm': [(-50,-14.1),(-14,-5.1),(-5,1),(1.1,4.1),(4.2,30)],
        'chair_reach_cm': [(-30,-0.1),(0,2.9),(3,8),(8.1,15),(15.1,32.3)],
        'one_leg_s': [(0,3.60),(3.61,7.51),(7.58,15.10),(15.12,29.98),(30,30)],
        'up_go_s': [(9.01,22),(7.51,9),(6.51,7.50),(5.71,6.50),(3.70,5.70)],
    },
}
STATUSES = {
    'matched': '落入原表区间',
    'not_measured': '未提供，不分组',
    'table_gap': '位于原表区间空隙，无法分组',
    'outside_table': '超出原表观测范围，无法分组',
}
SCENARIO_NOTE = '仅代入假设成绩重新查表；Q 分组是离散类别，不计算导数或将档位差解释为等距改善，不估计训练效果或死亡风险变化。'
