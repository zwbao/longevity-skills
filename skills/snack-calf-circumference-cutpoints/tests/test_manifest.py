"""Printed constants only; synthetic behavior cases do not establish reproduction."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets


def run(tmp_path, rows="calf_cm,34,cm\n", sex="male", age="70"):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + rows)
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
           "--measurements", str(path), "--out", str(tmp_path / "out")]
    if sex is not None:
        cmd += ["--sex", sex]
    if age is not None:
        cmd += ["--age", age]
    return subprocess.run(cmd, capture_output=True, text=True)


def outputs(tmp_path):
    return {k: v["value"] for k, v in json.loads(
        (tmp_path / "out/result.json").read_text())["outputs"].items()}


def test_printed_cutoffs_and_manifest():
    # Methods, Muscle mass, PDF p. 3 and Table 1 footnote, PDF p. 6.
    # Printed: "< 34 cm for men and < 32 cm for women".
    # Constant transcription check, NOT a printed personal example.
    assert presets.CUTPOINTS_CM == {"male": 34, "female": 32}
    manifest = json.loads((ROOT / "skill.json").read_text())
    assert {i["key"]: i["unit"] for i in manifest["inputs"]
            if i["from"] == "measurements"} == presets.INPUT_UNITS
    assert manifest["validation"]["status"] == "draft"


@pytest.mark.parametrize("sex,cm,category,cutoff", [
    ("male", "33.9", "below_cutpoint", 34),
    ("male", "34", "not_below_cutpoint", 34),
    ("male", "34.1", "not_below_cutpoint", 34),
    ("female", "31.9", "below_cutpoint", 32),
    ("female", "32", "not_below_cutpoint", 32),
    ("female", "32.1", "not_below_cutpoint", 32),
])
def test_synthetic_boundaries(tmp_path, sex, cm, category, cutoff):
    # Software boundary fixtures, not individuals printed in the paper.
    assert run(tmp_path, f"calf_cm,{cm},cm\n", sex).returncode == 0
    result = outputs(tmp_path)
    assert result["calf_cm"] == float(cm)
    assert result["cutoff_cm"] == cutoff
    assert result["low_calf_category"] == category
    report = (tmp_path / "out/report.md").read_text()
    assert report.index("论文卡片") < report.index("你的结果")
    assert presets.BOUNDARY in report and "边界:" in report
    assert "水肿" in report and "草稿" in report


@pytest.mark.parametrize("rows,sex,category", [
    ("小腿围,340,mm\n", "男", "not_below_cutpoint"),
    ("Calf circumference,0.32,m\n", "女", "not_below_cutpoint"),
    ("CC,12,in\n", "female", "below_cutpoint"),
])
def test_units_and_aliases(tmp_path, rows, sex, category):
    assert run(tmp_path, rows, sex).returncode == 0
    assert outputs(tmp_path)["low_calf_category"] == category


@pytest.mark.parametrize("rows,sex,age", [
    ("calf_cm,34,kg\n", "male", "70"),
    ("calf_cm,340,cm\n", "male", "70"),
    ("calf_cm,0,cm\n", "male", "70"),
    ("calf_cm,nan,cm\n", "male", "70"),
    ("calf_cm,inf,cm\n", "male", "70"),
    ("calf_cm,no,cm\n", "male", "70"),
    ("", "male", "70"),
    ("小腿围,34,\n", "male", "70"),
    ("calf_cm,34,cm\n", None, "70"),
    ("calf_cm,34,cm\n", "unknown", "70"),
    ("calf_cm,34,cm\n", "male", None),
    ("calf_cm,34,cm\n", "male", "59"),
    ("calf_cm,34,cm\n", "male", "nan"),
    ("calf_cm,34,cm\n", "male", "bad"),
    ("calf_cm,34,cm\ncalf_cm,33,cm\n", "male", "70"),
])
def test_bad_inputs_exit_three_and_clear_results(tmp_path, rows, sex, age):
    assert run(tmp_path).returncode == 0
    assert run(tmp_path, rows, sex, age).returncode == 3
    assert json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert not (tmp_path / "out/result.json").exists()
    report = (tmp_path / "out/report.md").read_text()
    assert "你的结果" not in report
    assert "论文卡片" in report and presets.BOUNDARY in report


def test_missing_arguments_and_recovery(tmp_path):
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
           "--out", str(tmp_path / "out")]
    assert subprocess.run(cmd, capture_output=True).returncode == 3
    problems = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert {p["key"] for p in problems} >= {"calf_cm", "age", "sex"}
    assert run(tmp_path).returncode == 0
    assert not (tmp_path / "out/problems.json").exists()


def test_unreadable_file(tmp_path):
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
           "--measurements", str(tmp_path / "absent.csv"),
           "--age", "70", "--sex", "male", "--out", str(tmp_path / "out")]
    assert subprocess.run(cmd, capture_output=True).returncode == 3
    assert (tmp_path / "out/problems.json").exists()
