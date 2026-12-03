"""S5 point ORs, Liang et al., npj Aging 12, 136 (2026).

All fitted constants are transcribed, at printed precision, from S5.
References/table-s5.md holds the cells including CIs. CIs are NOT multiplied.
Numeric category codes below are interface encodings, not fitted constants.
"""

MODELS = {
    "charls": dict(label="CHARLS 2011", min_age=45, age=1.13, sex=2.22,
                   not_married=1.01, education_code=(1, 0.74, 1.08),
                   smoking_code=(1, 1.37, 4.66), drinking=0.80, bmi_kg_m2=1.08),
    "clhls": dict(label="CLHLS 2012", min_age=65, age=1.14, sex=23.22,
                  not_married=1.35, education_code=(1, 0.74, 1.23),
                  smoking_code=(1, 0.81, 3.77), drinking=0.94, bmi_kg_m2=1.13),
    "chns": dict(label="CHNS 2009", min_age=30, age=1.19, sex=5.02,
                 not_married=0.72, education_code=(1, 0.77, 1.02),
                 smoking_code=(1, 1.65, 6.34), drinking=0.68, bmi_kg_m2=1.22),
}
INPUT_UNITS = dict(age="a", reference_age="a", bmi_kg_m2="kg/m2",
                   reference_bmi_kg_m2="kg/m2", not_married="1",
                   education_code="1", smoking_code="1", drinking="1")
# Software plausibility guards; not clinical cutoffs or fitted sample extrema.
INPUT_RANGES = dict(age=(30, 120), reference_age=(30, 120), bmi_kg_m2=(10, 80),
                    reference_bmi_kg_m2=(10, 80), not_married=(0, 1),
                    education_code=(0, 2), smoking_code=(0, 2), drinking=(0, 1))
CATEGORIES = {
    "sex": ("女（Female）", "男（Male）"),
    "not_married": ("已婚", "非已婚"),
    "education_code": (">=primary high school（原文类别）", "文盲", "小学"),
    "smoking_code": ("不吸烟（Non-smoking）", "既往吸烟（Ever Smoking / Ex-smoker）", "目前吸烟"),
    "drinking": ("不饮酒（No）", "饮酒（Yes）"),
}
MODEL_KEYS = ("age", "sex", "not_married", "education_code", "smoking_code", "drinking", "bmi_kg_m2")
TARGET_KEYS = ("bmi_kg_m2", "smoking_code", "drinking")
BOUNDARY = "这是中国成人横断面关联模型的相对优势比，不是个人患病概率、CKM分期、未来进展预测或干预疗效；不能据此开始或停止药物，也不能把饮酒相关OR解读为饮酒建议。"
MODEL_NOTE = "S5主效应模型；暂定验证，尚无论文完整个人实例可独立复现。较大年龄或BMI差会放大印出OR四舍五入的误差；精确适用上限未公布。"
