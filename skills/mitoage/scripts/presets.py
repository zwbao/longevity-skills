"""Constants from Supplementary Data 1, MitoAge G2:G28; no refitting."""
import csv
from pathlib import Path

with (Path(__file__).resolve().parents[1] / "data/coefficients.csv").open() as handle:
    ROWS = list(csv.DictReader(handle))
WEIGHTS = {"s" + r["SeqId"].replace("-", "_") + "_ln_rfu": float(r["Weight"]) for r in ROWS[:25]}
INTERCEPT = float(ROWS[25]["Weight"])
MALE_WEIGHT = float(ROWS[26]["Weight"])
INPUT_UNIT = "1"  # ln of the RFU numerical value is dimensionless, not a concentration.
INPUT_RANGE = (-20, 30)  # Engineering guard only; not a paper-derived clinical cutoff.
OBSERVED_AGES = (22, 92)
TITLE = "MitoAge 蛋白评分"
BOUNDARY = "本评分仍在验证，只描述公开模型中的线性关系，不代表线粒体年龄、疾病诊断、寿命或干预效果；不能据此开始或停止药物。"
