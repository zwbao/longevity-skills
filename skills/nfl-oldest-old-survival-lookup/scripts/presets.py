"""Frozen numeric cells from Extended Data Table 8, Lorenz et al. (2026)."""
import csv
from pathlib import Path

INPUT_KEY = "nfl_pg_ml"
INPUT_UNIT = "pg/mL"
TITLE = "高龄队列血浆 NfL 生存查表"
BOUNDARY = "这是预印本在年龄、性别和日常活动能力固定为队列均值时的查表值，不是个人剩余寿命预测，也不是阿尔茨海默病诊断；未在中国人群或其他检测平台校准，不能据此决定治疗、开始或停用药物。浓度情景差异不代表降低 NfL 后的因果获益。"
COHORTS = {
    "dutch_centenarians": {"label": "荷兰自报认知健康百岁老人", "horizons": (1, 2, 3), "median": 50.5},
    "danish_centenarians": {"label": "丹麦 1915 West 百岁老人", "horizons": (1, 2, 3), "median": 49.3},
    "danish_nonagenarians": {"label": "丹麦 1905 九十多岁老人", "horizons": (2, 4, 6), "median": 34.1},
}
VALUE_KEYS = ("rmst_years", "rmst_ci_lower_years", "rmst_ci_upper_years",
              "rmst_difference_months", "survival_percent", "survival_ci_lower_percent",
              "survival_ci_upper_percent")
with (Path(__file__).resolve().parents[1] / "data/table8.csv").open() as f:
    TABLE = [{k: v if k == "cohort" else float(v) for k, v in row.items()}
             for row in csv.DictReader(f)]


def points(cohort):
    return sorted({row[INPUT_KEY] for row in TABLE if row["cohort"] == cohort})


def lookup(cohort, nfl, horizon):
    """Exact printed point only; no rounding, interpolation or extrapolation."""
    row = next(r for r in TABLE if r["cohort"] == cohort and r[INPUT_KEY] == nfl
               and r["horizon_years"] == horizon)
    return {**row, "reference_nfl_pg_ml": COHORTS[cohort]["median"]}
