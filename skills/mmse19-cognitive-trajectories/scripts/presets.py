"""Printed rules: Cipolli et al., GeroScience 2026, Methods PDF pp.3–4."""
SCORE_MIN = 0
SCORE_MAX = 19
DEFICIT_MAX = 12
SCORE_KEYS = ('mmse19_first_score', 'mmse19_second_score', 'mmse19_third_score')
VISIT_LABELS = ('首次', '第二次', '第三次')
INPUT_UNITS = {**dict.fromkeys(SCORE_KEYS, '1'), 'scale_max_score': '1',
               'age': 'a', 'sex': '1'}
STATE_LABELS = {'no_deficit': '未达认知缺损筛查阈值', 'deficit': '达到认知缺损筛查阈值'}
TRAJECTORY_LABELS = {'stable': '稳定', 'worsening': '恶化',
                     'improving': '改善', 'fluctuating': '波动'}
BOUNDARY = ('仅按论文的19分简版MMSE筛查状态描述三次认知轨迹，不能诊断痴呆、'
            '预测个人死亡概率或寿命，也不能据此开始或停止用药；30分版MMSE不可换算后套用。')
