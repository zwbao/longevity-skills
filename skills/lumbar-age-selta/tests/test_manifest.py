"""Printed inputs and outputs: Luo et al., npj Digital Medicine 9:709 (2026), Fig. 6a.

54 years old
L1-L3: 53.71 (Age Delta=-0.29)
L3-L4: 56.34 (Age Selta=2.63 < 3)
L4-L5: 63.04 (Age Selta=9.33 > 3)
L5-S1: 55.10 (Age Selta=1.39 < 3)

Other fixtures below are deliberately invalid inputs or synthetic boundary probes;
they do not supply validation examples. No image inference is tested or claimed.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/personal_report.py"
PAPER_ROWS = [
    ("L1-L3 predicted age", "53.71", "years"),
    ("L3-L4 predicted age", "56.34", "years"),
    ("L4-L5 predicted age", "63.04", "years"),
    ("L5-S1 predicted age", "55.10", "years"),
]


def run_report(tmp_path, rows=None, age="54", baseline="normal", sex=None):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + "\n".join(",".join(r) for r in (PAPER_ROWS if rows is None else rows)) + "\n")
    out = tmp_path / "out"
    args = [sys.executable, str(SCRIPT), "--measurements", str(path), "--out", str(out)]
    if age is not None:
        args += ["--age", age]
    if baseline is not None:
        args += ["--baseline-status", baseline]
    if sex is not None:
        args += ["--sex", sex]
    proc = subprocess.run(args, text=True, capture_output=True)
    return proc, out


def outputs(out):
    return {k: v["value"] for k, v in json.loads((out / "result.json").read_text())["outputs"].items()}


def test_figure_6a_printed_example(tmp_path):
    proc, out = run_report(tmp_path, sex="male")
    assert proc.returncode == 0, proc.stderr
    result = outputs(out)
    # Figure annotations are rounded to hundredths; 0.005 a is half a printed unit.
    assert result["baseline_age_delta_years"] == pytest.approx(-0.29, abs=0.005)
    for segment, expected in [("l3_l4", 2.63), ("l4_l5", 9.33), ("l5_s1", 1.39)]:
        assert result[f"{segment}_age_selta_years"] == pytest.approx(expected, abs=0.005)
        assert result[f"{segment}_absolute_selta_years"] == pytest.approx(expected, abs=0.005)
    assert result["l4_l5_threshold_status"] == "above_positive_threshold"
    assert result["l3_l4_threshold_status"] == result["l5_s1_threshold_status"] == "within_absolute_threshold"
    report = (out / "report.md").read_text()
    assert report.index("论文卡片") < report.index("本次结果")
    assert "10.1038/s41746-026-02848-3" in report and "边界:" in report
    assert "不能据此开始或停用药物" in report


def test_manifest_and_presets_agree():
    sys.path.insert(0, str(ROOT / "scripts"))
    import presets
    manifest = json.loads((ROOT / "skill.json").read_text())
    inputs = {x["key"]: x for x in manifest["inputs"]}
    assert set(x["key"] for x in manifest["inputs"] if x["from"] == "measurements") == set(presets.AGE_KEYS)
    for key in presets.AGE_KEYS:
        assert inputs[key]["unit"] == "a"
        assert inputs[key]["range"] == list(presets.PREDICTION_RANGE)
        assert inputs[key]["accept"] == {}
    assert inputs["age"]["range"] == list(presets.CHRONOLOGICAL_RANGE)
    assert manifest["population"]["age_years"] == list(presets.STUDY_AGE_RANGE)
    assert presets.SELTA_CUTOFF_YEARS == 3
    assert manifest["validation"]["status"] == "reproduced"
    assert "targets_flag" not in manifest["entry"]
    assert {x["key"] for x in manifest["outputs"]} == set(presets.OUTPUT_KEYS)


@pytest.mark.parametrize("value,status", [
    ("53.71", "within_absolute_threshold"),  # exactly +3
    ("47.71", "within_absolute_threshold"),  # exactly -3
    ("53.7101", "above_positive_threshold"),
    ("47.7099", "negative_threshold_disagreement"),
])
def test_threshold_boundaries_without_rounding(tmp_path, value, status):
    # Synthetic probes of the printed 3-year rule, not paper examples.
    rows = list(PAPER_ROWS)
    rows[0] = (rows[0][0], "50.71", "a")
    rows[1] = (rows[1][0], value, "a")
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 0, proc.stderr
    assert outputs(out)["l3_l4_threshold_status"] == status
    if status == "negative_threshold_disagreement":
        assert "原文两种阈值表述在此不一致" in (out / "report.md").read_text()


@pytest.mark.parametrize("bad_value,bad_unit", [
    ("53.71", "mg/L"), ("151", "a"), ("nan", "a"),
    ("inf", "a"), ("not-a-number", "a"), ("-1", "a"),
])
def test_bad_measurement_exits_three(tmp_path, bad_value, bad_unit):
    rows = list(PAPER_ROWS)
    rows[0] = (rows[0][0], bad_value, bad_unit)
    proc, out = run_report(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert all(v is None for v in outputs(out).values())
    assert "9.33" not in (out / "report.md").read_text()


@pytest.mark.parametrize("age,baseline", [(None, "normal"), ("oops", "normal"),
    ("nan", "normal"), ("121", "normal"), ("54", None), ("54", "unknown"),
    ("54", "abnormal"), ("54", "typo")])
def test_missing_or_invalid_context_exits_three(tmp_path, age, baseline):
    proc, out = run_report(tmp_path, age=age, baseline=baseline)
    assert proc.returncode == 3, proc.stderr
    assert all(v is None for v in outputs(out).values())
    assert "论文卡片" in (out / "report.md").read_text()


def test_missing_region_and_stale_results(tmp_path):
    proc, out = run_report(tmp_path)
    assert proc.returncode == 0
    proc, out = run_report(tmp_path, PAPER_ROWS[:-1])
    assert proc.returncode == 3
    assert all(v is None for v in outputs(out).values())
    proc, out = run_report(tmp_path)
    assert proc.returncode == 0
    assert not (out / "problems.json").exists()


def test_aliases_and_sex_do_not_change_formula(tmp_path):
    rows = [(f"{seg}预测年龄", row[1], "岁") for seg, row in zip(
        ["L1-L3", "L3-L4", "L4-L5", "L5-S1"], PAPER_ROWS)]
    proc, out = run_report(tmp_path, rows, sex="female")
    assert proc.returncode == 0, proc.stderr
    assert outputs(out)["l4_l5_age_selta_years"] == pytest.approx(9.33, abs=0.005)


def test_outside_study_age_is_explained(tmp_path):
    proc, out = run_report(tmp_path, age="85")
    assert proc.returncode == 0
    assert "超出论文样本年龄范围" in (out / "report.md").read_text()
