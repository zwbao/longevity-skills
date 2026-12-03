"""Printed threshold transcription and synthetic contract tests, not paper examples.

Methods, High-Error Patient Analysis:
Patients with absolute age deviation exceeding 15 years were classified as “high-error” cases.
No individual predicted-age / chronological-age / deviation example is printed in
the inspected full text or supplement. Synthetic ages below only exercise the
printed threshold and its strict inequality; validation must remain draft.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets


def run_report(tmp_path, rows="raw_ecg_age_years,75,a\n", age="60"):
    source = tmp_path / "measurements.csv"
    source.write_text("marker,value,unit\n" + rows, encoding="utf-8")
    out = tmp_path / "out"
    command = [sys.executable, str(ROOT / "scripts/personal_report.py"),
               "--measurements", str(source), "--out", str(out)]
    if age is not None:
        command += ["--age", age]
    proc = subprocess.run(command, text=True, capture_output=True)
    return proc, out, (out / "report.md").read_text(encoding="utf-8")


def test_printed_threshold_and_manifest():
    assert presets.HIGH_ERROR_THRESHOLD_YEARS == 15
    manifest = json.loads((ROOT / "skill.json").read_text())
    specs = {item["key"]: item for item in manifest["inputs"]}
    assert set(specs) == set(presets.INPUT_UNITS)
    for key, unit in presets.INPUT_UNITS.items():
        assert specs[key]["unit"] == unit
        assert specs[key]["range"] == list(presets.INPUT_RANGES[key])
    assert manifest["validation"]["status"] == "draft"
    assert manifest["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert manifest["inputs_status"] == "draft"
    assert manifest["entry"]["measurements_header"] == ["marker", "value", "unit"]


@pytest.mark.parametrize("predicted", ["75", "45"])
def test_synthetic_exact_threshold_is_not_high(tmp_path, predicted):
    proc, out, report = run_report(tmp_path, f"raw_ecg_age_years,{predicted},a\n")
    assert proc.returncode == 0, proc.stderr
    outputs = json.loads((out / "result.json").read_text())["outputs"]
    # 15 is the printed threshold, not a printed individual's result.
    assert outputs["absolute_age_deviation_years"]["value"] == 15
    assert abs(outputs["age_deviation_years"]["value"]) == 15
    assert (outputs["age_deviation_years"]["value"] > 0) == (predicted == "75")
    assert outputs["deviation_group"]["value"] == "not_above_threshold"
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "预印本，未经同行评审" in report
    assert "边界:" in report
    assert "不能据此开始或停用药物" in report


@pytest.mark.parametrize("predicted,group", [
    ("75.0001", "high_deviation"), ("44.9999", "high_deviation"),
    ("74.9999", "not_above_threshold"), ("45.0001", "not_above_threshold"),
])
def test_strict_threshold_both_directions(tmp_path, predicted, group):
    proc, out, _ = run_report(tmp_path, f"raw_ecg_age_years,{predicted},a\n")
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / "result.json").read_text())["outputs"]["deviation_group"]["value"] == group


@pytest.mark.parametrize("name,number,unit", [
    ("原始心电预测年龄", "75", "岁"), ("predicted_age", "900", "mo"),
    ("raw ECG age", "75", "years"),
])
def test_aliases_and_units(tmp_path, name, number, unit):
    proc, out, _ = run_report(tmp_path, f"{name},{number},{unit}\n")
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / "result.json").read_text())["outputs"]["absolute_age_deviation_years"]["value"] == 15


@pytest.mark.parametrize("rows,age,kind", [
    ("raw_ecg_age_years,75,kg\n", "60", "unit"),
    ("raw_ecg_age_years,750,a\n", "60", "range"),
    ("", "60", "missing"),
    ("raw_ecg_age_years,75,a\n", None, "missing"),
    ("raw_ecg_age_years,75,a\n", "130", "range"),
    ("raw_ecg_age_years,75,a\n", "bad", "value"),
    ("raw_ecg_age_years,75,a\n", "nan", "value"),
    ("raw_ecg_age_years,nan,a\n", "60", "parse"),
    ("raw_ecg_age_years,75,a\nraw_ecg_age_years,76,a\n", "60", "duplicate"),
])
def test_invalid_inputs_exit_three_and_clear_stale_output(tmp_path, rows, age, kind):
    proc, out, _ = run_report(tmp_path)
    assert proc.returncode == 0
    proc, out, report = run_report(tmp_path, rows, age)
    assert proc.returncode == 3, proc.stderr
    assert not (out / "result.json").exists()
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert kind in {item["kind"] for item in problems}
    assert "## 你的结果" not in report
    assert "## 论文卡片" in report
    proc, out, _ = run_report(tmp_path)
    assert proc.returncode == 0
    assert not (out / "problems.json").exists()


def test_missing_file_is_structured_problem(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(tmp_path / "absent.csv"),
                           "--age", "60", "--out", str(out)], capture_output=True, text=True)
    assert proc.returncode == 3
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
