"""Printed calibration check; not a published individual worked example.

Hyvärinen et al., glag219, Methods / Exposure prints 142 J/kg/min as
the absolute cut-point and 187 J/kg/min as mean walk-test-derived PAEE,
and states that scaling makes the mean correspond to the absolute cut-point.
The 187 -> 142 identity below checks that statement, not clinical validity.
Supplement eFigure 3's 2 kJ/kg/day -> 6 m example belongs to a different
regression output and is deliberately not claimed as validation here.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def run_report(tmp_path, rows="walk_paee_j_kg_min,187,J/kg/min\n", age="75"):
    source = tmp_path / "measurements.csv"
    source.write_text("marker,value,unit\n" + rows, encoding="utf-8")
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(source), "--out", str(out)]
    if age is not None:
        args += ["--age", age]
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, out


def test_printed_mean_calibration(tmp_path):
    proc, out = run_report(tmp_path)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["relative_threshold_j_kg_min"]["value"] == pytest.approx(142, abs=1e-12)
    assert result["absolute_threshold_j_kg_min"]["value"] == 142
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "边界:" in report
    assert "10.1093/gerona/glag219" in report
    assert "验证状态：草稿" in report


def test_manifest_matches_presets():
    import presets
    manifest = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in manifest["inputs"]}
    assert set(specs) == set(presets.INPUT_UNITS)
    for key, unit in presets.INPUT_UNITS.items():
        assert specs[key]["unit"] == unit
        assert specs[key]["range"] == list(presets.INPUT_RANGES[key])
    assert manifest["validation"]["status"] == "draft"
    assert presets.ABSOLUTE_THRESHOLD == 142
    assert presets.COHORT_WALK_MEAN == 187


def test_alias_and_exact_conversion(tmp_path):
    proc, out = run_report(tmp_path, "惯常步行净活动能耗率,0.187,kJ/kg/min\n")
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["relative_threshold_j_kg_min"]["value"] == pytest.approx(142, abs=1e-12)


@pytest.mark.parametrize("rows,age,kind", [
    ("walk_paee_j_kg_min,187,kcal/day\n", "75", "unit"),
    ("walk_paee_j_kg_min,187000,J/kg/min\n", "75", "range"),
    ("walk_paee_j_kg_min,0,J/kg/min\n", "75", "range"),
    ("walk_paee_j_kg_min,nan,J/kg/min\n", "75", "parse"),
    ("walk_paee_j_kg_min,inf,J/kg/min\n", "75", "parse"),
    ("", "75", "missing"),
    ("惯常步行净活动能耗率,187,\n", "75", "unit_missing"),
    ("walk_paee_j_kg_min,187,J/kg/min\n", None, "missing"),
    ("walk_paee_j_kg_min,187,J/kg/min\n", "bad", "value"),
    ("walk_paee_j_kg_min,187,J/kg/min\n", "nan", "range"),
    ("walk_paee_j_kg_min,187,J/kg/min\n", "74", "range"),
    ("walk_paee_j_kg_min,187,J/kg/min\n", "86", "range"),
])
def test_bad_input_exit_three_and_no_stale_result(tmp_path, rows, age, kind):
    proc, out = run_report(tmp_path)
    assert proc.returncode == 0
    proc, out = run_report(tmp_path, rows, age)
    assert proc.returncode == 3, proc.stderr
    assert not (out / "result.json").exists()
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert any(p["kind"] == kind for p in problems)
    report = (out / "report.md").read_text()
    assert "## 你的结果" not in report
    assert "## 论文卡片" in report
    assert "边界:" in report


def test_missing_file_and_recovery(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(tmp_path / "missing.csv"),
                           "--age", "75", "--out", str(out)], capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    assert (out / "problems.json").exists()
    proc, out = run_report(tmp_path)
    assert proc.returncode == 0, proc.stderr
    assert not (out / "problems.json").exists()
