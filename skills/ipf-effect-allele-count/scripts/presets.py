"""Frozen Supplementary Table 6, p. 9 (Campisi et al., npj Aging, 2026).

rsID, Risk allele, Non-effect allele; the last printed column is a reference
number, NOT a weight. Methods / Effect allele count specifies equal weights.
"""

ALLELES = [
    ("rs11191865", "A", "G"),
    ("rs12610495", "G", "A"),
    ("rs1278769", "G", "A"),
    ("rs1981997", "G", "A"),
    ("rs2034650", "A", "G"),
    ("rs2076295", "G", "T"),
    ("rs2609255", "G", "T"),
    ("rs2736100", "A", "C"),
    ("rs35705950", "T", "G"),
    ("rs4387287", "A", "C"),
    ("rs4727443", "C", "A"),
    ("rs5743890", "T", "C"),
    ("rs5743894", "C", "T"),
    ("rs6793295", "C", "T"),
    ("rs7725218", "G", "A"),
    ("rs7934606", "C", "T"),
    ("rs3893252", "T", "C"),
]

# Diploid called allele copies: integer 0, 1, 2. No imputed dosage accepted.
INPUTS = {f"{rs}_{ea.lower()}_count": ("1", (0, 2)) for rs, ea, _ in ALLELES}
MAX_COUNT = 2 * len(ALLELES)
BOUNDARY = (
    "本报告只按论文指定的17个位点计算等权风险等位基因计数，属于探索性遗传负担读出；"
    "不用于诊断、估计个人患病概率、肺功能或寿命，也不能据此开始、停止或调整药物。"
)
