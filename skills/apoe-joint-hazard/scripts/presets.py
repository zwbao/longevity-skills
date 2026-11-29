"""Printed total log-HRs; no fitted, recalled, or reconstructed constants."""

ALLELE_KEY = "apoe_e4_count"
ALLELE_UNIT = "1"
ALLELE_RANGE = (0, 2)
# Supplement 2, Table S1 B32 (= S2 B41), S3 B41, S4 B41.
TOTAL_BETA = {"EUR": 0.683, "AFR": 0.316, "AMR": 0.025}
GROUP_ZH = {
    "EUR": "HRS 欧洲相似祖源组",
    "AFR": "HRS 非洲相似祖源组",
    "AMR": "HRS 美洲混合祖源组",
}
SOURCE_TABLE = {"EUR": "Table S1 / S2", "AFR": "Table S3", "AMR": "Table S4"}
BOUNDARY = (
    "预印本，未经同行评审；结果是观察性队列的 APOE ε4 剂量关联危险比，"
    "不是个人患病概率、诊断或因果效应，不预测发病年龄、寿命或治疗收益。"
    "未在东亚祖源人群验证，不能据此开始、停用或调整药物。"
)
