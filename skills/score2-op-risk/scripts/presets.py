"""Printed SCORE2-OP constants, EHJ 2021, DOI 10.1093/eurheartj/ehab312.

Supplementary Methods Table 3 supplies four-decimal coefficients and S10;
Table 2 supplies centring and meanLP; Table 1 supplies region rescaling.
No parameters are inferred or fitted. See references/contract.md for conflicts.
"""
TITLE = 'SCORE2-OP 老年人 10 年心血管事件风险（暂定版）'
BOUNDARY = ('本报告仅为已发表模型的暂定估计，地区校准尚未复现论文算例；'
            '不是诊断、寿命预测或治疗获益预测，不能据此开始、停用或调整药物。')
DRAFT_NOTE = ('原始风险算例可复现，但补充方法表 1 与表 3 的地区校准参数不一致，'
              '因此地区风险及目标比较均为暂定结果。')
LEVER_NOTE = ('这里只替换输入并重算同一预测模型，差值单位为百分点；'
              '不是干预的因果效应、治疗获益或建议目标。吸烟状态切换不代表戒烟后立即获得的风险变化。')
MEASUREMENTS = (
    ('sbp_mmhg', '收缩压', 'mmHg'),
    ('tc_mmol_l', '总胆固醇', 'mmol/L'),
    ('hdl_mmol_l', '高密度脂蛋白胆固醇', 'mmol/L'),
    ('current_smoking', '当前吸烟', '1'),
    ('diabetes', '糖尿病史', '1'),
    ('prior_cvd', '既往心血管病', '1'),
)
MODIFIABLE = ('sbp_mmhg', 'tc_mmol_l', 'hdl_mmol_l', 'current_smoking')
CENTRES = {'age': 73, 'sbp_mmhg': 150, 'tc_mmol_l': 6, 'hdl_mmol_l': 1.4}
# SBP is per 1 mmHg here, as printed in Methods Table 3 (main Table 2 uses 10 mmHg).
COEFFICIENTS = {
    'male': {'age': 0.0634, 'diabetes': 0.4245, 'current_smoking': 0.3524,
             'sbp_mmhg': 0.0094, 'tc_mmol_l': 0.0850, 'hdl_mmol_l': -0.3564,
             'age_diabetes': -0.0174, 'age_current_smoking': -0.0247,
             'age_sbp_mmhg': -0.0005, 'age_tc_mmol_l': 0.0073, 'age_hdl_mmol_l': 0.0091},
    'female': {'age': 0.0789, 'diabetes': 0.6010, 'current_smoking': 0.4921,
               'sbp_mmhg': 0.0102, 'tc_mmol_l': 0.0605, 'hdl_mmol_l': -0.3040,
               'age_diabetes': -0.0107, 'age_current_smoking': -0.0255,
               'age_sbp_mmhg': -0.0004, 'age_tc_mmol_l': -0.0009, 'age_hdl_mmol_l': 0.0154},
}
BASE_SURVIVAL_10Y = {'male': 0.7576, 'female': 0.8082}
MEAN_LP = {'male': 0.0929, 'female': 0.229}
SCALES = {
    'low': {'male': (-0.34, 1.19), 'female': (-0.52, 1.01)},
    'moderate': {'male': (0.01, 1.25), 'female': (-0.1, 1.1)},
    'high': {'male': (0.08, 1.15), 'female': (0.38, 1.09)},
    'very_high': {'male': (0.05, 0.7), 'female': (0.38, 0.69)},
}
REGION_ZH = {'low': '低风险地区', 'moderate': '中等风险地区', 'high': '高风险地区', 'very_high': '极高风险地区'}
# Publication-era country groups, Supplementary Table 2; not a live geography service.
COUNTRIES = {
    'low': ['France', 'Israel', 'Spain', 'Netherlands', 'Switzerland', 'Denmark',
            'Norway', 'Luxembourg', 'Belgium', 'United Kingdom'],
    'moderate': ['Iceland', 'Portugal', 'Sweden', 'Italy', 'San Marino', 'Ireland',
                 'Cyprus', 'Finland', 'Austria', 'Malta', 'USA', 'Greece', 'Germany', 'Slovenia'],
    'high': ['Albania', 'Czech Republic', 'Turkey', 'Kazakhstan', 'Croatia', 'Poland',
             'Estonia', 'Slovakia', 'Hungary', 'Bosnia and Herzegovina'],
    'very_high': ['Armenia', 'Lithuania', 'Georgia', 'Latvia', 'Serbia', 'Romania',
                  'Montenegro', 'Russian Federation', 'TFYR Macedonia', 'Belarus',
                  'Azerbaijan', 'Bulgaria', 'Republic of Moldova', 'Ukraine', 'Kyrgyzstan',
                  'Uzbekistan', 'Egypt', 'Morocco', 'Syria', 'Tunisia', 'Lebanon', 'Algeria', 'Libya'],
}
COUNTRY_ALIASES = {
    '英国': 'United Kingdom', 'uk': 'United Kingdom', '美国': 'USA', 'united states': 'USA',
    '法国': 'France', '以色列': 'Israel', '西班牙': 'Spain', '荷兰': 'Netherlands',
    '瑞士': 'Switzerland', '丹麦': 'Denmark', '挪威': 'Norway', '卢森堡': 'Luxembourg',
    '比利时': 'Belgium', '冰岛': 'Iceland', '葡萄牙': 'Portugal', '瑞典': 'Sweden',
    '意大利': 'Italy', '圣马力诺': 'San Marino', '爱尔兰': 'Ireland', '塞浦路斯': 'Cyprus',
    '芬兰': 'Finland', '奥地利': 'Austria', '马耳他': 'Malta', '希腊': 'Greece',
    '德国': 'Germany', '斯洛文尼亚': 'Slovenia', '阿尔巴尼亚': 'Albania',
    '捷克': 'Czech Republic', '土耳其': 'Turkey', '哈萨克斯坦': 'Kazakhstan',
    '克罗地亚': 'Croatia', '波兰': 'Poland', '爱沙尼亚': 'Estonia', '斯洛伐克': 'Slovakia',
    '匈牙利': 'Hungary', '波黑': 'Bosnia and Herzegovina', '亚美尼亚': 'Armenia',
    '立陶宛': 'Lithuania', '格鲁吉亚': 'Georgia', '拉脱维亚': 'Latvia', '塞尔维亚': 'Serbia',
    '罗马尼亚': 'Romania', '黑山': 'Montenegro', '俄罗斯': 'Russian Federation',
    'russia': 'Russian Federation', '北马其顿': 'TFYR Macedonia', 'north macedonia': 'TFYR Macedonia',
    '白俄罗斯': 'Belarus', '阿塞拜疆': 'Azerbaijan', '保加利亚': 'Bulgaria',
    '摩尔多瓦': 'Republic of Moldova', '乌克兰': 'Ukraine', '吉尔吉斯斯坦': 'Kyrgyzstan',
    '乌兹别克斯坦': 'Uzbekistan', '埃及': 'Egypt', '摩洛哥': 'Morocco', '叙利亚': 'Syria',
    '突尼斯': 'Tunisia', '黎巴嫩': 'Lebanon', '阿尔及利亚': 'Algeria', '利比亚': 'Libya',
}
