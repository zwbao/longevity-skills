"""Printed lookup cells: Appendix Table 23, p 67 (PDF page 68).

Group boundaries follow Methods p 5: the first three groups include their
upper endpoint. These tests reproduce the published lookup, not EHR inference.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())


@pytest.mark.parametrize("age,lower,mean,upper", [
    (40, -2.634, -1.891, -1.148),
    (45, -2.773, -1.921, -1.069),
    (50, -2.799, -1.803, -0.806),
    (55, -2.888, -1.726, -0.564),
    (60, -2.892, -1.526, -0.16),
    (65, -2.776, -1.273, 0.23),
])
def test_appendix_table_23_printed_lookup(age, lower, mean, upper):
    # The printed age column selects the printed three threshold cells.
    # No individual-level model prediction is asserted here.
    for gap, group in [(lower, 1), (mean, 2), (upper, 3)]:
        result = report.compute({"clinicalage_gap_years": gap}, age)
        assert result["lower_cutoff_years"] == lower
        assert result["mean_cutoff_years"] == mean
        assert result["upper_cutoff_years"] == upper
        assert result["clinicalage_group"] == group
        just_above = math.nextafter(gap, math.inf)
        assert report.compute({"clinicalage_gap_years": just_above}, age)["clinicalage_group"] == group + 1


def run(tmp_path, rows="clinicalage_gap_years,-2.634,a\n", extra=None):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + rows, encoding="utf-8")
    return subprocess.run([
        sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--measurements", str(path), "--age", "40", "--out", str(tmp_path / "out"),
        *(extra or []),
    ], capture_output=True, text=True)


def outputs(tmp_path):
    return {k: v["value"] for k, v in json.loads((tmp_path / "out/result.json").read_text())["outputs"].items()}


def test_manifest_matches_presets():
    specs = {x["key"]: x for x in MANIFEST["inputs"] if x["from"] == "measurements"}
    assert {k: s["unit"] for k, s in specs.items()} == presets.INPUT_UNITS
    assert {k: tuple(s["range"]) for k, s in specs.items()} == presets.INPUT_RANGES
    assert MANIFEST["inputs_status"] == "verified"


def test_printed_lookup_cli_and_paper_card(tmp_path):
    assert run(tmp_path).returncode == 0
    result = outputs(tmp_path)
    assert result["clinicalage_gap_years"] == -2.634
    assert result["clinicalage_group"] == 1
    assert result["lower_cutoff_years"] == -2.634
    assert result["mean_cutoff_years"] == -1.891
    assert result["upper_cutoff_years"] == -1.148
    text = (tmp_path / "out/report.md").read_text()
    assert text.index("论文卡片") < text.index("你的结果")
    assert "10.1016/j.landig.2026.101060" in text
    assert "边界:" in text and presets.BOUNDARY in text


def test_total_age_input_reaches_printed_cutoff_without_float_drift(tmp_path):
    # 37.366 is a synthetic engineering fixture (40 + the printed -2.634),
    # not an individual age prediction reported by the authors.
    assert run(tmp_path, "ClinicalAge,37.366,years\n").returncode == 0
    result = outputs(tmp_path)
    assert result["clinicalage_gap_years"] == -2.634
    assert result["clinicalage_group"] == 1
    assert run(tmp_path, "ClinicalAge,37.366000001,years\n").returncode == 0
    assert outputs(tmp_path)["clinicalage_group"] == 2


@pytest.mark.parametrize("rows,extra", [
    ("clinicalage_gap_years,-2.634,mg/L\n", []),
    ("clinicalage_gap_years,-41,a\n", []),
    ("ClinicalAge,151,a\n", []),
    ("clinicalage_gap_years,nan,a\n", []),
    ("clinicalage_gap_years,inf,a\n", []),
    ("clinicalage_gap_years,text,a\n", []),
    ("", []),
    ("PhenoAge,37.366,a\n", []),
    ("clinicalage_gap_years,-2.634,a\nClinicalAge,37.366,a\n", []),
    ("clinicalage_gap_years,-2.634,a\n", ["--age", "42"]),
    ("clinicalage_gap_years,-2.634,a\n", ["--age", "40.5"]),
    ("clinicalage_gap_years,-2.634,a\n", ["--age", "70"]),
    ("clinicalage_gap_years,-2.634,a\n", ["--age", "nan"]),
    ("clinicalage_gap_years,-2.634,a\n", ["--sex", "invalid"]),
    ("ClinicalAge,0,a\n", ["--age", "65"]),
    ("clinicalage_gap_years,100,a\n", ["--age", "65"]),
])
def test_invalid_input_exits_three_without_result(tmp_path, rows, extra):
    assert run(tmp_path, rows, extra).returncode == 3
    assert (tmp_path / "out/problems.json").exists()
    assert all(x is None for x in outputs(tmp_path).values())
    text = (tmp_path / "out/report.md").read_text()
    assert "论文卡片" in text and presets.BOUNDARY in text
    assert "你的结果" not in text


def test_missing_arguments_are_structured(tmp_path):
    result = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                             "--out", str(tmp_path / "out")], capture_output=True)
    assert result.returncode == 3
    problems = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert {p["key"] for p in problems} >= {"clinicalage", "age_years"}


def test_aliases_and_sex_do_not_change_combined_thresholds(tmp_path):
    for sex in ("male", "female", "unknown"):
        assert run(tmp_path, "ClinicalAge差值,-2.634,岁\n", ["--sex", sex]).returncode == 0
        assert outputs(tmp_path)["clinicalage_group"] == 1


def test_invalid_run_clears_previous_results(tmp_path):
    assert run(tmp_path).returncode == 0
    assert run(tmp_path, "clinicalage_gap_years,-2.634,kg\n").returncode == 3
    assert all(x is None for x in outputs(tmp_path).values())
