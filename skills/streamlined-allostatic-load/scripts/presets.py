"""Printed constants: Walts et al., GeroScience 2026, Tables 1–2 and Methods.

This implements the explicitly named five-component Methods definition.
Supplementary Table 5's 0–6 range is NOT reconciled by inventing a sixth point.
"""
TITLE = '精简应激负荷评分'
BOUNDARY = '本报告仅按论文规则汇总测量，不诊断压力、抑郁或其他疾病，不预测个人寿命或癌症风险；不能据此开始、停用或调整任何药物。'
INPUT_UNITS = {
    'sbp_mmhg': 'mmHg', 'dbp_mmhg': 'mmHg', 'hba1c_pct': '%',
    'crp_mg_dl': 'mg/dL', 'bmi_kg_m2': 'kg/m^2', 'tc_mg_dl': 'mg/dL',
}
# Table 1; all inclusive. The HbA1c row explicitly also prints 6.5%.
CUTPOINTS = {
    'sbp_mmhg': 140, 'dbp_mmhg': 90, 'hba1c_pct': 6.5,
    'crp_mg_dl': 1, 'bmi_kg_m2': 25, 'tc_mg_dl': 200,
}
LOW_POINT, HIGH_POINT = 0, 1  # Table 1 footnote a.
HIGH_LOAD_MIN = 3  # Table 2: Low score (<3), High score (3+).
COMPONENT_LABELS = {
    'blood_pressure_point': '血压（收缩压或舒张压达阈值，只计一项）',
    'hba1c_point': '糖化血红蛋白', 'crp_point': 'C反应蛋白',
    'bmi_point': '体质指数', 'cholesterol_point': '总胆固醇',
}
AGE_BOUNDS = (40, 79)  # Methods: SCCS enrollment ages.
VALIDATION_NOTE = '仍在验证：采用正文五项定义，血压合并计一项并纳入总胆固醇；补充表报告的分数范围与此不一致，尚不能确认与作者实际程序完全相同。'
SCENARIO_NOTE = '目标仅为你指定数值下的评分重算，不是推荐目标或治疗效果。评分为阶梯函数，局部连续敏感度不适用；同一血压项的两个目标不能按单项变化相加。分数下降不等于疾病风险或心理压力一定下降。'
