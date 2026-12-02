"""Software checks; no individual worked example is printed in the paper.

Expected ages below come from the author's released NHANES3.rda phenoage0
column, not this implementation. These checks do NOT upgrade draft validation.
"""
import csv
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())
CASES = json.loads((ROOT / "tests/upstream_examples.json").read_text())
MAPPING = {
    "albumin_g_l": "albumin_gL", "creatinine_umol_l": "creat_umol",
    "glucose_mmol_l": "glucose_mmol", "crp_mg_dl": "crp",
    "lymphocyte_pct": "lymph", "mcv_fl": "mcv", "rdw_pct": "rdw",
    "alp_u_l": "alp", "wbc_10e3_ul": "wbc",
}


def panel(case=CASES[0]):
    return [(k, case[v], presets.UNITS[k]) for k, v in MAPPING.items()]


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["marker", "value", "unit"])
        writer.writerows(rows)
    return path


def run(tmp_path, rows=None, age="48", targets=None):
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--biomarkers", str(write_csv(tmp_path / "input.csv", panel() if rows is None else rows)),
            "--out", str(tmp_path / "out")]
    if age is not None:
        args += ["--age", str(age)]
    if targets is not None:
        args += ["--targets", str(write_csv(tmp_path / "targets.csv", targets))]
    return subprocess.run(args, capture_output=True, text=True)


def test_source_constants_and_manifest():
    # R/phenoage_calc.R, orig == TRUE, BioAge commit b1f9fc02.
    assert presets.WEIGHTS == {
        "albumin_g_l": -0.03359355, "creatinine_umol_l": 0.009506491,
        "glucose_mmol_l": 0.1953192, "crp_mg_dl": 0.09536762,
        "lymphocyte_pct": -0.01199984, "mcv_fl": 0.02676401,
        "rdw_pct": 0.3306156, "alp_u_l": 0.001868778,
        "wbc_10e3_ul": 0.05542406, "age": 0.08035356,
    }
    assert presets.INTERCEPT == -19.90667
    assert (presets.HAZARD_NUMERATOR, presets.HAZARD_DENOMINATOR,
            presets.AGE_SCALE, presets.AGE_SLOPE, presets.AGE_INTERCEPT) == (
                1.51714, 0.007692696, 0.0055305, 0.090165, 141.50225)
    specs = {s["key"]: s["unit"] for s in MANIFEST["inputs"] if s["from"] == "measurements"}
    assert specs == presets.UNITS
    assert set(specs) == set(presets.WEIGHTS) - {"age"}
    assert MANIFEST["validation"]["status"] == "draft"


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["sampleID"])
def test_author_released_values_not_printed_paper_examples(tmp_path, case):
    result = run(tmp_path, panel(case), case["age"])
    assert result.returncode == 0, result.stderr
    values = json.loads((tmp_path / "out/result.json").read_text())["outputs"]
    assert values["bioage_phenoage"]["value"] == pytest.approx(case["phenoage0"], abs=1e-6)
    assert values["bioage_phenoage_advance"]["value"] == pytest.approx(case["phenoage0"] - case["age"], abs=1e-6)
    text = (tmp_path / "out/report.md").read_text()
    assert text.index("## 论文卡片") < text.index("## 你的结果")
    assert "10.1007/s11357-021-00480-5" in text
    assert "log(1+CRP)" in text
    assert "尚未复现论文印出的个人算例" in text
    assert presets.BOUNDARY in text


def test_unit_conversion_and_chinese_aliases(tmp_path):
    rows = [("白蛋白", 42, "g/L"), ("肌酐", 88.4017, "umol/L"),
            ("血糖", 5.55, "mmol/L"), ("CRP", 0.2, "mg/dL"),
            ("LYM%", 25, "%"), ("MCV", 90, "fL"), ("RDW-CV", 13, "%"),
            ("ALP", 60, "U/L"), ("WBC", 6, "10^3/uL")]
    assert run(tmp_path, rows).returncode == 0
    baseline = json.loads((tmp_path / "out/result.json").read_text())
    rows[:4] = [("ALB", 4.2, "g/dL"), ("CREA", 1, "mg/dL"),
                ("GLU", 100, "mg/dL"), ("超敏C反应蛋白", 2, "mg/L")]
    rows[-2:] = [("ALP", 1, "ukat/L"), ("白细胞计数", 6, "10^9/L")]
    assert run(tmp_path, rows).returncode == 0
    converted = json.loads((tmp_path / "out/result.json").read_text())
    for k, v in baseline["outputs"].items():
        assert converted["outputs"][k]["value"] == pytest.approx(v["value"], abs=1e-10)


@pytest.mark.parametrize("replacement,age", [
    (("crp_mg_dl", 0.2, "fL"), "48"),
    (("CRP", 2, ""), "48"),
    (("albumin_g_l", 700, "g/L"), "48"),
    (("crp_mg_dl", -1, "mg/dL"), "48"),
    (("crp_mg_dl", "nan", "mg/dL"), "48"),
    (None, None), (None, "bad"), (None, "nan"), (None, "19"),
])
def test_bad_inputs_exit_three_clear_stale_results(tmp_path, replacement, age):
    assert run(tmp_path).returncode == 0
    rows = panel()
    if replacement:
        rows[0 if replacement[0] == "albumin_g_l" else 3] = replacement
    result = run(tmp_path, rows, age)
    assert result.returncode == 3, result.stderr
    out = tmp_path / "out"
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    text = (out / "report.md").read_text()
    assert "这次没有计算" in text and "## 你的结果" not in text
    assert "## 论文卡片" in text and presets.BOUNDARY in text


def test_missing_measurement(tmp_path):
    assert run(tmp_path, panel()[:-1]).returncode == 3
    problems = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert any(p["key"] == "wbc_10e3_ul" and p["kind"] == "missing" for p in problems)


def test_targets_crp_sensitivity_and_combined_change(tmp_path):
    assert run(tmp_path, targets=[("CRP", 1, "mg/L"), ("ALB", 4.2, "g/dL")]).returncode == 0
    data = json.loads((tmp_path / "out/levers.json").read_text())
    sensitivity = {s["key"]: s for s in data["sensitivity"]}
    expected_slope = 0.09536762 / (0.090165 * (1 + CASES[0]["crp"]))
    assert sensitivity["crp_mg_dl"]["years_per_unit"] == pytest.approx(expected_slope)
    assert sensitivity["age"]["modifiable"] is False
    deltas = {r["key"]: r["phenoage_delta"] for r in data["levers"]}
    assert deltas["crp_mg_dl"] == pytest.approx(0.09536762 * math.log(1.1 / (1 + CASES[0]["crp"])) / 0.090165)
    assert deltas["albumin_g_l"] == pytest.approx(-0.03359355 * (42 - CASES[0]["albumin_gL"]) / 0.090165)
    assert data["targets"]["phenoage_delta"] == pytest.approx(sum(deltas.values()))
    assert data["targets"]["phenoage"] == pytest.approx(data["current"]["phenoage"] + sum(deltas.values()))


@pytest.mark.parametrize("targets", [[("age", 40, "a")], [("CRP", 1, "fL")], [("HbA1c", 5, "%")], []])
def test_invalid_targets(tmp_path, targets):
    assert run(tmp_path, targets=targets).returncode == 3
    assert not (tmp_path / "out/levers.json").exists()


def test_zero_crp_and_extreme_valid_values_are_finite():
    values = {s["key"]: s["range"][1] for s in MANIFEST["inputs"] if "range" in s}
    values["crp_mg_dl"] = 0
    assert math.isfinite(report.phenotypic_age(values))
