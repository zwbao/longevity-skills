"""Paper examples test resampling, not a clinical or age-prediction model.

All numerical reference cases have explicit sources below. The end-to-end
fixture is synthetic geometry, not a participant or a paper prediction.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from personal_report import angle_degrees, normalize_cycle, normalization_groups
import presets


def test_printed_cycle_extension():
    # Methods, Normalization of Segmented Data: original time-point labels
    # 1, 1, 2, 2, … 5, 5 map to normalized cycle-bins 1, 2, 3, 4, … 9, 10.
    # These are SOURCE INDICES, not fabricated coordinate measurements.
    source_labels = [1, 2, 3, 4, 5]
    expected_labels = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    assert normalize_cycle(source_labels, 10) == expected_labels
    assert len(normalize_cycle(source_labels, 10)) == 10


def test_printed_cycle_compression():
    # Same paragraph: 20 original points -> 10 bins by adjacent pairs:
    # 1 & 2, 3 & 4, … 17 & 18, 19 & 20. Test the stated membership, not
    # invented measured values or an invented average from a human subject.
    groups = [[j + 1 for j in group] for group in normalization_groups(20, 10)]
    assert groups[:2] == [[1, 2], [3, 4]]
    assert groups[-2:] == [[17, 18], [19, 20]]


def test_upstream_angle_reference():
    # AutoGaitA commit 784a2e2, tests/test_common2D_unit_3_analysis.py,
    # cases for test_angles. This is code-level verification, not a paper example.
    for center, lower, upper, expected in [
        ((0, 0), (1, 0), (0, 1), 90),
        ((0, 0), (1, 0), (0, 0.5), 90),
        ((0, 0), (1, 0), (2, 0), 0),
    ]:
        assert angle_degrees(center, lower, upper) == pytest.approx(expected)


def test_upstream_uneven_bins():
    # Same commit, tests/test_utils.py::test_define_bins_longer_trial and
    # test_define_bins_shorter_trial (literal published expected memberships).
    assert normalization_groups(8, 3) == [[0, 1, 2], [3, 4, 5], [6, 7]]
    assert [g[0] for g in normalization_groups(5, 12)] == [
        0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4
    ]


def test_manifest_matches_presets():
    manifest = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in manifest["inputs"] if s["from"] == "measurements"}
    assert set(specs) == set(presets.INPUT_UNITS)
    assert {k: v["unit"] for k, v in specs.items()} == presets.INPUT_UNITS
    assert {k: v["range"] for k, v in specs.items()} == presets.INPUT_RANGES


def fixture_rows():
    # Constant right angles translated along x. The angle expectation is the
    # upstream 90-degree reference above. No biological readout is fabricated.
    rows = []
    for frame, x in enumerate([0, 2, 4, 8, 8, 4]):
        values = {"time_s": frame / 100,
                  "hip_x_mm": x, "hip_y_mm": 800,
                  "knee_x_mm": x, "knee_y_mm": 400,
                  "ankle_x_mm": x + 100, "ankle_y_mm": 400,
                  "midfoot_x_mm": x + 100, "midfoot_y_mm": 0}
        for key, value in values.items():
            rows.append({"frame": str(frame), "item": key, "value": str(value),
                         "unit": presets.INPUT_UNITS[key]})
    return rows


def run_report(tmp_path, rows, extra=()):
    path = tmp_path / "coordinates.csv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["frame", "item", "value", "unit"])
        writer.writeheader()
        writer.writerows(rows)
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(path), "--out", str(out),
                           "--bins", "10", *extra], capture_output=True, text=True)
    return proc, out


def test_report_and_exact_unit_conversion(tmp_path):
    rows = fixture_rows()
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())
    # Literal published upstream angle reference; no expected patient value
    # is reverse-engineered from this script's output.
    assert result["outputs"]["ankle_angle_min_deg"]["value"] == pytest.approx(90)
    assert result["outputs"]["knee_angle_max_deg"]["value"] == pytest.approx(90)
    report = (out / "report.md").read_text()
    assert report.index("论文卡片") < report.index("本次测量")
    assert "边界：" + presets.BOUNDARY in report
    assert "归一化" in report and "临床" in report
    for row in rows:
        if row["unit"] == "mm":
            row["unit"] = "cm"
            row["value"] = str(float(row["value"]) / 10)
        else:
            row["unit"] = "ms"
            row["value"] = str(float(row["value"]) * 1000)
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / "result.json").read_text()) == result


@pytest.mark.parametrize("flaw", ["unit", "range", "missing", "nan", "duplicate",
                                  "time", "uneven", "zero_segment", "header"])
def test_bad_inputs_exit_three_without_stale_results(tmp_path, flaw):
    rows = fixture_rows()
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 0
    if flaw == "unit":
        rows[1]["unit"] = "pixels"
    elif flaw == "range":
        rows[1]["value"] = "1000000000"
    elif flaw == "missing":
        del rows[1]
    elif flaw == "nan":
        rows[1]["value"] = "NaN"
    elif flaw == "duplicate":
        rows.insert(1, dict(rows[1]))
    elif flaw == "time":
        rows[9]["value"] = rows[0]["value"]
    elif flaw == "uneven":
        rows[9]["value"] = "0.015"
    elif flaw == "zero_segment":
        rows[5]["value"] = rows[3]["value"]
    elif flaw == "header":
        for row in rows:
            row["frame"] = ""
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    assert not (out / "normalized_cycle.csv").exists()
    report = (out / "report.md").read_text()
    assert "论文卡片" in report and "这次没有计算" in report


def test_missing_file_and_invalid_argument(tmp_path):
    out = tmp_path / "out"
    for args in [[], ["--measurements", str(tmp_path / "absent.csv")],
                 ["--bins", "abc"], ["--age", "NaN"], ["--sex", "invalid"]]:
        proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                               "--out", str(out), *args], capture_output=True, text=True)
        assert proc.returncode == 3, proc.stderr
        assert (out / "problems.json").exists()
