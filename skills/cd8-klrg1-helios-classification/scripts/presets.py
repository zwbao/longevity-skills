"""Qualitative gates: Schenk et al., Aging Cell 2026, Figures 1a and 5.

None means the marker is not used at that branch, never a missing assay.
Count limits are input sanity limits, not biological reference intervals.
"""
from itertools import product

MARKERS = ("CD45RA", "CD28", "KLRG1", "Helios")
PATTERNS = tuple("".join(p) for p in product("np", repeat=4))
INPUT_KEYS = tuple(f"cd8_{p}_count" for p in PATTERNS)
COUNT_UNIT = "1"
COUNT_RANGE = (0, 1_000_000_000)
GATES = {
    "A": ("p", "p", "n", None),
    "B": ("p", "p", "p", "n"),
    "C": ("p", "p", "p", "p"),
    "D": ("n", "p", "n", None),
    "E": ("n", "p", "p", "n"),
    "F": ("n", "p", "p", "p"),
    "G": ("n", "n", None, "n"),
    "H": ("p", "n", None, "n"),
    "I": ("p", "n", None, "p"),
}
BOUNDARY = (
    "本报告仅按论文表型规则描述该次样本的 CD8+ T 细胞组成；"
    "不诊断免疫衰老，不计算免疫年龄，不预测个人感染风险或疫苗效果，"
    "不能据此开始、停止或调整药物及疫苗。"
)


def phenotype_label(pattern):
    return " ".join(marker + ("+" if sign == "p" else "−")
                    for marker, sign in zip(MARKERS, pattern))


def gate_label(gate):
    return " ".join(marker + ("±" if sign is None else "+" if sign == "p" else "−")
                    for marker, sign in zip(MARKERS, gate))
