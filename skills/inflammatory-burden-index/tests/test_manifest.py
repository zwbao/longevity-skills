"""IBI contract checks. No complete printed patient example was found.

The first test checks the published boundary, not end-to-end reproduction.
Other fixtures are synthetic software checks of the printed algebra and units;
they do not supply evidence for validation.status = reproduced.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())
ROWS = [("C反应蛋白", 2.5, "mg/L"), ("中性粒细胞计数", 4.5, "10^9/L"),
        ("淋巴细胞计数", 1.8, "10^9/L")]


def test_printed_s4_boundary():
    # Supplementary Information, Fig. S4C/D (PDF p. 4):
    # "Low-IBI stratum (IBI < 1.496)."
    # "High-IBI stratum (IBI ≥ 1.496)."
    assert presets.IBI_THRESHOLD == 1.496
    assert report.stratum(1.496) == "high"
    assert report.stratum(1.496 - 1e-9) == "low"
    assert MANIFEST["validation"]["status"] == "draft"


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["marker", "value", "unit"])
        w.writerows(rows)
    return path


def run_cli(tmp_path, rows=ROWS, targets=None, extra=()):
    source = write_csv(tmp_path / "labs.csv", rows)
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--biomarkers", str(source), "--out", str(out), *extra]
    if targets is not None:
        args += ["--targets", str(write_csv(tmp_path / "targets.csv", targets))]
    result = subprocess.run(args, text=True, capture_output=True)
    return result, out


def test_manifest_matches_presets():
    specs = {s["key"]: s for s in MANIFEST["inputs"] if s["from"] == "measurements"}
    assert list(specs) == [key for key, _, _ in presets.BIOMARKERS]
    for key, label, unit in presets.BIOMARKERS:
        assert (specs[key]["label_zh"], specs[key]["unit"]) == (label, unit)
    assert specs["crp_mg_l"]["accept"]["mg/dL"] == 10
    assert specs["neutrophils_10e9_l"]["accept"]["/μL"] == 0.001


def test_normal_result_follows_printed_algebra(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0, proc.stderr
    values = json.loads((out / "result.json").read_text())["outputs"]
    # Methods, IBI = CRP (mg/L) × (neutrophil count/lymphocyte count).
    # Synthetic calculation; no invented paper example or expected prediction.
    assert values["ibi_mg_l"]["value"] == pytest.approx(2.5 * (4.5 / 1.8))
    assert values["nlr"]["value"] == pytest.approx(4.5 / 1.8)
    text = (out / "report.md").read_text()
    assert text.index("## 论文卡片") < text.index("## 你的结果")
    assert "10.1038/s41514-026-00459-6" in text
    assert "边界：" in text and presets.BOUNDARY in text
    assert "尚未复现" in text
    assert presets.THRESHOLD_NOTE in text


@pytest.mark.parametrize("index,value,unit", [
    (0, 2.5, "mmol/L"), (0, 2.5, ""), (0, 1001, "mg/L"),
    (1, -1, "10^9/L"), (1, 60, "%"), (2, 0, "10^9/L"),
    (2, "NaN", "10^9/L"), (2, "<0.1", "10^9/L"),
])
def test_invalid_input_exit_3_without_readout(tmp_path, index, value, unit):
    rows = list(ROWS)
    rows[index] = (rows[index][0], value, unit)
    proc, out = run_cli(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "levers.json").exists()
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())
    text = (out / "report.md").read_text()
    assert "## 你的结果" not in text
    assert "## 论文卡片" in text and presets.BOUNDARY in text


def test_missing_measurement_exit_3(tmp_path):
    proc, out = run_cli(tmp_path, ROWS[:-1])
    assert proc.returncode == 3
    assert "缺少淋巴细胞计数" in (out / "problems.json").read_text()


def test_units_preserve_result(tmp_path):
    proc, out = run_cli(tmp_path, [("CRP", 0.25, "mg/dL"),
        ("NEUT#", 4500, "/μL"), ("LYMPH#", 1.8, "10^3/μL")])
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / "result.json").read_text())["outputs"]["ibi_mg_l"]["value"] == pytest.approx(2.5 * (4.5 / 1.8))


def test_targets_and_analytic_sensitivity(tmp_path):
    proc, out = run_cli(tmp_path, targets=[("CRP", 0.1, "mg/dL"), ("NEUT#", 3, "10^9/L")])
    assert proc.returncode == 0, proc.stderr
    data = json.loads((out / "levers.json").read_text())
    assert data["schema"] == "longevity-levers/1"
    current = 2.5 * (4.5 / 1.8)
    assert data["current"]["ibi_mg_l"] == pytest.approx(current)
    assert data["targets"]["ibi_mg_l"] == pytest.approx(1 * (3 / 1.8))
    changes = {item["key"]: item for item in data["levers"]}
    assert changes["crp_mg_l"]["ibi_delta"] == pytest.approx(1 * (4.5 / 1.8) - current)
    slopes = {item["key"]: item["ibi_per_unit"] for item in data["sensitivity"]}
    assert slopes["crp_mg_l"] == pytest.approx(4.5 / 1.8)
    assert slopes["neutrophils_10e9_l"] == pytest.approx(2.5 / 1.8)
    assert slopes["lymphocytes_10e9_l"] == pytest.approx(-2.5 * 4.5 / 1.8**2)


def test_bad_targets_clear_previous_results(tmp_path):
    proc, out = run_cli(tmp_path)
    assert proc.returncode == 0
    proc, out = run_cli(tmp_path, targets=[("LYMPH#", 0, "10^9/L")])
    assert proc.returncode == 3
    assert not (out / "levers.json").exists()
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())


def test_unknown_target_is_not_silently_ignored(tmp_path):
    proc, out = run_cli(tmp_path, targets=[("typo_crpp", 1, "mg/L")])
    assert proc.returncode == 3
    assert "typo_crpp" in (out / "problems.json").read_text()


def test_missing_file_exit_3(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--biomarkers", str(tmp_path / "absent.csv"), "--out", str(out)], capture_output=True)
    assert proc.returncode == 3
    assert (out / "problems.json").exists()
