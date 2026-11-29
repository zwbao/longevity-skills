"""Printed concentrations exercise the interface, not reproduction of MBA8/AIMR.

Results 3.1 prints approximately 250 pg/mL, Participant A 819.12 pg/mL
and Participant B 198 pg/mL. It does not print outputs of this comparison.
Accordingly validation remains draft; the position strings below test our
explicit arithmetic convention, not a published clinical classification.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets


def run(tmp_path, rows="ANGPTL8,819.12,pg/mL\n", extra=()):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + rows)
    return subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(path), "--out", str(tmp_path / "out"),
                           *extra], capture_output=True, text=True)


def outputs(tmp_path):
    return {k: v["value"] for k, v in json.loads(
        (tmp_path / "out/result.json").read_text())["outputs"].items()}


def test_printed_reference_and_manifest():
    manifest = json.loads((ROOT / "skill.json").read_text())
    assert presets.REFERENCE_PG_ML == 250  # Results 3.1, Figure 2D discussion.
    assert {s["key"]: s["unit"] for s in manifest["inputs"]
            if s["from"] == "measurements"} == presets.INPUT_UNITS
    assert manifest["validation"]["status"] == "draft"


@pytest.mark.parametrize("value,position", [(819.12, "above"), (198, "below")])
def test_printed_case_concentrations_interface(tmp_path, value, position):
    assert run(tmp_path, f"ANGPTL8,{value},pg/mL\n").returncode == 0
    data = outputs(tmp_path)
    assert data == {"angptl8_pg_ml": value, "reference_pg_ml": 250,
                    "reference_position": position}
    report = (tmp_path / "out/report.md").read_text()
    assert report.index("论文卡片") < report.index("你的结果")
    assert presets.BOUNDARY in report and "边界:" in report
    assert "非临床验证阈值" in report and "仍在验证" in report
    assert "生物年龄：" not in report and "死亡概率：" not in report


def test_exact_reference_is_not_assigned_to_a_risk_group(tmp_path):
    assert run(tmp_path, "ANGPTL8,250,pg/mL\n").returncode == 0
    assert outputs(tmp_path)["reference_position"] == "at_reference"
    assert "等号归属" in (tmp_path / "out/report.md").read_text()


@pytest.mark.parametrize("row", ["ANGPTL8,0.81912,ng/mL", "血管生成素样蛋白8,819.12,ng/L"])
def test_units_and_aliases(tmp_path, row):
    assert run(tmp_path, row + "\n").returncode == 0
    assert outputs(tmp_path)["angptl8_pg_ml"] == pytest.approx(819.12)
    assert outputs(tmp_path)["reference_position"] == "above"


@pytest.mark.parametrize("rows,extra", [
    ("ANGPTL8,198,mmol/L\n", ()), ("ANGPTL8,10001,pg/mL\n", ()),
    ("ANGPTL8,-1,pg/mL\n", ()), ("ANGPTL8,nan,pg/mL\n", ()),
    ("ANGPTL8,<198,pg/mL\n", ()), ("ANGPTL8,198,\n", ()), ("", ()),
    ("ANGPTL8,198,pg/mL,extra\n", ()),
    ("ANGPTL8,198,pg/mL\nANGPTL8,819.12,pg/mL\n", ()),
    ("ANGPTL3,198,pg/mL\n", ()),
    ("ANGPTL8,198,pg/mL\n", ("--age", "bad")),
    ("ANGPTL8,198,pg/mL\n", ("--sex", "bad")),
])
def test_bad_input_stops_without_result(tmp_path, rows, extra):
    assert run(tmp_path).returncode == 0  # Reusing output must not retain old results.
    assert run(tmp_path, rows, extra).returncode == 3
    assert (tmp_path / "out/problems.json").exists()
    assert all(v is None for v in outputs(tmp_path).values())
    text = (tmp_path / "out/report.md").read_text()
    assert "你的结果" not in text
    assert "ANGPTL8：819.12 pg/mL。" not in text  # Diagnostic input values may remain.
    assert "论文卡片" in text and presets.BOUNDARY in text


def test_missing_file_argument(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(tmp_path / "out")], capture_output=True)
    assert proc.returncode == 3
    assert json.loads((tmp_path / "out/problems.json").read_text())["problems"]


def test_context_does_not_change_position(tmp_path):
    assert run(tmp_path, extra=("--age", "100", "--sex", "female")).returncode == 0
    assert outputs(tmp_path)["reference_position"] == "above"
    assert "超出" in (tmp_path / "out/report.md").read_text()
