"""Eq. (1) and the author's complete released TAGS weights, frozen 2026-12-03."""
import csv
from pathlib import Path

CLOCKS = ("Horvath", "Hannum", "PhenoAge", "GrimAge", "DunedinPACE")
GENE_COUNTS = dict(zip(CLOCKS, (52, 155, 470, 730, 3443)))
NORMALIZATION = "edger-tmm-log2cpm-prior2"
UNIT = "1"  # Dimensionless log expression, NOT a raw abundance ratio.
EXPRESSION_RANGE = (-30, 30)  # Broad implementation guard, not a paper cutoff.
BOUNDARY = (
    "TAGS 原始分数是研究用的基因表达加权平均，不是生物年龄、衰老速度或个人患病及死亡风险；"
    "未经年龄和细胞组成校正，正负号不能判定衰老加速或减速。不能据此开始、停止或调整药物。"
)
DATA = Path(__file__).resolve().parents[1] / "data"


def output_key(clock):
    return "tags_" + clock.lower() + "_raw"


def load_weights():
    models = {}
    for clock in CLOCKS:
        with (DATA / f"Significant_DEG_{clock}_fdr01.csv").open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        weights = {r["geneID"] + "_log2cpm": float(r["coeff_log2"]) for r in rows}
        if len(weights) != GENE_COUNTS[clock] or len(rows) != len(weights):
            raise ValueError(f"Invalid frozen weight table: {clock}")
        models[clock] = weights
    return models
