"""Xian et al. 2026, Supplementary Table 2 (printed PDF pp. 26–32).

No fitted or reconstructed constants. TSV cells concatenate only the line
wraps in the publisher's table. Bounds below are interface plausibility
guards, not published validation limits or clinical thresholds.
"""
import csv
from pathlib import Path

INPUT_SPECS = {
    "age": ("a", (18, 110)),
    "onset_age_years": ("a", (0, 110)),
    "reference_onset_age_years": ("a", (0, 110)),
}
with (Path(__file__).resolve().parents[1] / "data/table2.tsv").open() as f:
    COEFFICIENTS = {
        row["phecode"]: {
            key: float(row[key])
            for key in ("coefficient_onset", "coefficient_age_onset")
        }
        for row in csv.DictReader(f, delimiter="\t")
    }

BOUNDARY = (
    "这是观察性回归模型在同一当前年龄、同一性别下的关联差值，"
    "不是你的实际CCI、生物年龄、死亡概率或干预效果；首次记录年龄受就医和记录完整性影响。"
    "既往首次诊断年龄不能作为可改变的目标，不能把不同疾病的差值相加，"
    "不能据此开始或停止任何药物。"
)
