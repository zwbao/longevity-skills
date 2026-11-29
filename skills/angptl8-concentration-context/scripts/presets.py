"""The sole biological reference is printed in Results 3.1 (Figure 2D).

250 is approximate, not a validated cutoff or a fitted prediction equation.
"""
TITLE = "ANGPTL8 浓度的探索性研究对照"
REFERENCE_PG_ML = 250
INPUT_UNITS = {"angptl8_pg_ml": "pg/mL"}
COHORT_AGE_YEARS = (23, 98)  # Results 3.1; overall cohort, not assay reference range.
POSITION_ZH = {
    "below": "低于论文约略参考位置",
    "at_reference": "等于论文约略参考位置；不划入高低风险组",
    "above": "高于论文约略参考位置",
}
BOUNDARY = ("约 250 pg/mL 是人群模型偏依赖分析的探索性参考位置，非临床验证阈值；"
            "本报告不能诊断脂肪衰老、计算个人生物年龄或死亡概率，也不能据此开始、停止或调整药物。")
