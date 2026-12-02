"""Expected values copied from Lorenz et al. 2026, Extended Data Table 8.

Written before the lookup implementation. No fitted or inferred constants.
Each tuple is RMST, lower, upper (years), delta (months), S, lower, upper (%).
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PRINTED_100 = [
    ("dutch_centenarians", 101, 1, (0.80, 0.76, 0.84, -0.4, 63.3, 57.1, 69.6)),
    ("dutch_centenarians", 101, 2, (1.29, 1.19, 1.39, -1.3, 33.3, 26.8, 39.7)),
    ("dutch_centenarians", 101, 3, (1.50, 1.36, 1.65, -2.3, 12.6, 7.9, 17.3)),
    ("danish_centenarians", 100, 1, (0.88, 0.83, 0.92, -0.4, 68.1, 59.8, 76.4)),
    ("danish_centenarians", 100, 2, (1.37, 1.25, 1.48, -1.9, 32.5, 23.2, 41.8)),
    ("danish_centenarians", 100, 3, (1.58, 1.40, 1.76, -3.6, 12.5, 6.2, 18.8)),
    ("danish_nonagenarians", 93, 2, (1.69, 1.60, 1.79, -1.0, 66.7, 58.9, 74.4)),
    ("danish_nonagenarians", 93, 4, (2.66, 2.41, 2.91, -3.6, 32.1, 23.5, 40.7)),
    ("danish_nonagenarians", 93, 6, (3.08, 2.70, 3.45, -6.3, 12.1, 5.9, 18.2)),
]
KEYS = ("rmst_years", "rmst_ci_lower_years", "rmst_ci_upper_years",
        "rmst_difference_months", "survival_percent", "survival_ci_lower_percent",
        "survival_ci_upper_percent")


def run(tmp_path, measurement="NfL,100,pg/mL", cohort="dutch_centenarians",
        age="101", horizon="3", extra=(), target=None):
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--out", str(tmp_path / "out")]
    for flag, value in (("--cohort", cohort), ("--age", age), ("--horizon", horizon)):
        if value is not None:
            args += [flag, str(value)]
    if measurement is not None:
        path = tmp_path / "input.csv"
        path.write_text("item,value,unit\n" + measurement + "\n")
        args += ["--measurements", str(path)]
    if target is not None:
        path = tmp_path / "targets.csv"
        path.write_text("item,value,unit\n" + target + "\n")
        args += ["--targets", str(path)]
    return subprocess.run(args + list(extra), capture_output=True, text=True), tmp_path / "out"


def outputs(out):
    return {k: v["value"] for k, v in json.loads((out / "result.json").read_text())["outputs"].items()}


@pytest.mark.parametrize("cohort,age,horizon,expected", PRINTED_100)
def test_table8_printed_100(tmp_path, cohort, age, horizon, expected):
    proc, out = run(tmp_path, cohort=cohort, age=age, horizon=horizon)
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert got["nfl_pg_ml"] == 100
    assert tuple(got[k] for k in KEYS) == expected
    report = (out / "report.md").read_text()
    assert report.index("论文卡片") < report.index("查表结果")
    assert "预印本，未经同行评审" in report
    assert "边界:" in report and "不是个人剩余寿命预测" in report


def test_table8_median_and_target(tmp_path):
    proc, out = run(tmp_path, measurement="血浆神经丝轻链,50.5,ng/L", target="NfL,0.1,ng/mL")
    assert proc.returncode == 0, proc.stderr
    got = outputs(out)
    assert tuple(got[k] for k in KEYS) == (1.69, 1.56, 1.82, 0.0, 19.2, 14.4, 24.1)
    levers = json.loads((out / "levers.json").read_text())
    assert levers["targets"]["outputs"]["rmst_years"] == 1.50
    assert levers["targets"]["outputs"]["survival_percent"] == 12.6
    assert levers["levers"][0]["to"] == 100


@pytest.mark.parametrize("kwargs", [
    {"measurement": None}, {"measurement": "NfL,100,mmol/L"},
    {"measurement": "NfL,100,"}, {"measurement": "NfL,-1,pg/mL"},
    {"measurement": "NfL,100000,pg/mL"}, {"measurement": "NfL,75,pg/mL"},
    {"measurement": "NfL,nan,pg/mL"}, {"measurement": "NfL,50.5001,pg/mL"},
    {"measurement": "serum NfL,100,pg/mL"},
    {"cohort": None}, {"cohort": "unknown"}, {"horizon": None},
    {"horizon": "4"}, {"age": None}, {"age": "50"}, {"age": "nan"},
    {"age": "93"}, {"cohort": "danish_nonagenarians", "age": "101", "horizon": "2"},
    {"extra": ("--sex", "unknown")}, {"target": "NfL,75,pg/mL"},
])
def test_invalid_inputs_exit3(tmp_path, kwargs):
    proc, out = run(tmp_path, **kwargs)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "levers.json").exists()
    assert all(v is None for v in outputs(out).values())
    report = (out / "report.md").read_text()
    assert "论文卡片" in report and "边界:" in report
    assert "12.6" not in report


def test_manifest_and_table_integrity():
    sys.path.insert(0, str(ROOT / "scripts"))
    import presets
    manifest = json.loads((ROOT / "skill.json").read_text())
    spec = next(x for x in manifest["inputs"] if x["key"] == presets.INPUT_KEY)
    assert spec["unit"] == presets.INPUT_UNIT == "pg/mL"
    assert spec["accept"] == {"ng/L": 1, "ng/mL": 1000}
    assert manifest["validation"]["status"] == "draft"
    assert manifest["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert manifest["validation"]["examples"]
    assert len(presets.TABLE) == 66  # 22 printed NfL rows, each at three horizons
    for row in presets.TABLE:
        assert 0 <= row["rmst_ci_lower_years"] <= row["rmst_years"] <= row["rmst_ci_upper_years"]
        assert 0 <= row["survival_ci_lower_percent"] <= row["survival_percent"] <= row["survival_ci_upper_percent"] <= 100


def test_failed_rerun_clears_stale_results(tmp_path):
    proc, out = run(tmp_path)
    assert proc.returncode == 0
    proc, _ = run(tmp_path, measurement="NfL,75,pg/mL")
    assert proc.returncode == 3
    assert all(v is None for v in outputs(out).values())
    assert not (out / "levers.json").exists()
