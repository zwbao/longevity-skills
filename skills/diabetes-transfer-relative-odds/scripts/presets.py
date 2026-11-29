"""Printed ORs: Wang et al., medRxiv 2026, Tables S11 (p9), S12 (p10).

Only terms allowed to differ in this conditional contrast are retained.
All omitted terms cancel, rather than being assigned zero values.
"""
GATEWAY = {
    # age, female, ever smoked (S11 column OR)
    'charls': (0.987, 1.643, 1.023),
    'hrs': (0.979, 1.450, 1.336),
    'klosa': (1.053, 1.820, 1.034),
    'lasi': (1.027, 0.958, 1.000),
    'mhas': (1.000, 1.760, 1.000),
    'haalsi': (1.073, 1.394, 2.569),
    'share': (1.037, 2.339, 2.269),
    'elsa': (1.000, 1.042, 0.851),
}
HRS = {
    # age, female, former/current, never/current, BMI,
    # GED, HS graduate, some college, college+ (vs less than HS)
    'black': (0.998, 1.042, 0.809, 0.695, 1.000, 1.030, 0.709, 0.593, 0.338),
    'hispanic': (0.994, 1.208, 0.981, 0.981, 1.000, 0.745, 0.739, 0.390, 0.351),
    'other': (0.999, 1.026, 0.992, 0.972, 1.000, 1.033, 1.002, 0.982, 0.939),
    'white': (1.008, 1.261, 0.530, 0.471, 0.997, 0.806, 0.691, 0.554, 0.448),
}
SOURCES = {
    'gateway-charls': 'KLoSA + LASI + SHARE', 'gateway-hrs': 'CHARLS',
    'gateway-klosa': 'LASI + HAALSI + SHARE', 'gateway-lasi': 'CHARLS + HAALSI + ELSA',
    'gateway-mhas': 'CHARLS + HAALSI + SHARE + ELSA', 'gateway-haalsi': 'KLoSA',
    'gateway-share': 'HRS + CHARLS + KLoSA + LASI + MHAS',
    'gateway-elsa': 'HRS + CHARLS + MHAS + HAALSI + SHARE',
    'hrs-black': 'Hispanic + White', 'hrs-hispanic': 'White + Black',
    'hrs-other': 'White + Black', 'hrs-white': 'Hispanic + Black',
}
MODELS = tuple(SOURCES)
COMMON_KEYS = ('age_years', 'female', 'smoking_status')
HRS_KEYS = COMMON_KEYS + ('bmi_kg_m2', 'education')
SMOKING = {0: '目前吸烟', 1: '既往吸烟', 2: '从不吸烟'}
EDUCATION = {1: '未高中毕业', 2: 'GED', 3: '高中毕业', 4: '部分大学教育', 5: '大学及以上'}
TITLE = '糖尿病人群自报健康结局的条件相对优势比'
BOUNDARY = ('预印本，未经同行评审；结果是在同一分组模型、其他协变量相同条件下的关联优势比，'
            '不是个人患病概率、风险比、未来风险或改变行为后的因果效应，不能据此开始或停止用药。')


def keys_for(model):
    return HRS_KEYS if model.startswith('hrs-') else COMMON_KEYS


def outcome_for(model):
    return '自评视力为一般或差' if model.startswith('hrs-') else '自报疼痛或视力损害（至少一项）'
