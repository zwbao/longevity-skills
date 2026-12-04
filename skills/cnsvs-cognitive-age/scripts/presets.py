"""McFarland & Valera 2026, Table S12 (printed pp. 47–48).

Positive years-per-point factors multiply (100 - standard score).
Methods pp. 33–34 provide the mean and age bounds. No constants were fitted.
"""
REFERENCE_SCORE = 100.0
AGE_BOUNDS = (18.0, 90.0)
# Input guard only, not a published diagnostic or validity threshold.
SCORE_RANGE = (-100.0, 200.0)
DOMAINS = {
    "simple_attention": {"label_zh": "简单注意", "name": "Simple Attention", "years_per_point": 32.79},
    "reaction_time": {"label_zh": "反应时间", "name": "Reaction Time", "years_per_point": 2.04},
    "verbal_memory": {"label_zh": "言语记忆", "name": "Verbal Memory", "years_per_point": 5.31},
    "motor_speed": {"label_zh": "运动速度", "name": "Motor Speed", "years_per_point": 4.50},
    "composite_memory": {"label_zh": "复合记忆", "name": "Composite Memory", "years_per_point": 4.14},
    "cognitive_flexibility": {"label_zh": "认知灵活性", "name": "Cognitive Flexibility", "years_per_point": 2.24},
    "executive_function": {"label_zh": "执行功能", "name": "Executive Function", "years_per_point": 2.19},
    "psychomotor_speed": {"label_zh": "精神运动速度", "name": "Psychomotor Speed", "years_per_point": 1.77},
    "visual_memory": {"label_zh": "视觉记忆", "name": "Visual Memory", "years_per_point": 4.57},
    "reasoning": {"label_zh": "推理", "name": "Reasoning", "years_per_point": 5.65},
    "complex_attention": {"label_zh": "复杂注意", "name": "Complex Attention", "years_per_point": 4.41},
    "processing_speed": {"label_zh": "处理速度", "name": "Processing Speed", "years_per_point": 1.30},
    "social_acuity": {"label_zh": "社会敏锐度", "name": "Social Acuity", "years_per_point": 25.46},
    "working_memory": {"label_zh": "工作记忆", "name": "Working Memory", "years_per_point": 6.31},
    "sustained_attention": {"label_zh": "持续注意", "name": "Sustained Attention", "years_per_point": 6.45},
}
BOUNDARY = (
    "预印本，未经同行评审；结果只是 CNS Vital Signs 年龄校正标准分的年龄等效换算，"
    "不是大脑实际衰老年数，不用于诊断脑损伤、痴呆或判断个人能力、可信度及法律责任；"
    "不能据此开始或停止药物。"
)
