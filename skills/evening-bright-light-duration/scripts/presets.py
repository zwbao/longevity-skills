"""Wu et al., GeroScience 2026, Table 3; checked against ESM 1 Tables S21–S23."""
TITLE = '晚间强光暴露时长与眼病关联'
KEY = 'evening_over_2250_lx_h'
INPUT_UNITS = {KEY: 'h'}
WINDOW = '20:30–23:30'
MAX_HOURS = 3.0  # Duration of the Methods / Statistical analysis window.
LIGHT_THRESHOLD_LX = 2250  # Strictly greater than, not greater than or equal to.
# Per-hour HR, lower and upper 95% confidence limits, in this order.
ASSOCIATIONS = {
    'overall': (1.096, 1.041, 1.155),
    'amd': (1.105, 0.975, 1.253),
    'cataract': (1.077, 1.017, 1.140),
    'glaucoma': (1.167, 1.072, 1.271),
    'poag': (1.184, 1.038, 1.351),
}
LABELS = {
    'overall': '任一年龄相关眼病', 'amd': '年龄相关黄斑变性（AMD）',
    'cataract': '白内障', 'glaucoma': '总体青光眼', 'poag': '原发性开角型青光眼（POAG）',
}
BOUNDARY = ('这是观察性队列的暴露时长关联换算，不是个人发病概率、诊断或因果获益；'
            '不能据此开始、停用或调整药物，也不能将零暴露解释为没有眼病风险。')
SCENARIO_NOTE = ('目标仅为你指定的测量情景；保持其他协变量相同，按论文的对数线性关联计算。'
                 '数值下降不证明减少强光会带来同等疾病风险下降，不自动推荐照明目标。')
