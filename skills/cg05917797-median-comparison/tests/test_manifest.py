"""Figure 2 transcription and synthetic integration tests; no personal example is printed.

Maihofer et al., medRxiv 2026, Figure 2 caption:
"The median cg05917797 methylation m-value was 4.66."
Checking this constant is not reproduction of a patient prediction. All other
inputs below are synthetic software checks; validation must remain draft.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text(encoding="utf-8"))


def run_report(tmp_path, rows, extra=()):
    source = tmp_path / "measurements.csv"
    source.write_text("marker,value,unit\n" + rows, encoding="utf-8")
    out = tmp_path / "out"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/personal_report.py"),
         "--measurements", str(source), "--out", str(out), *extra],
        text=True, capture_output=True,
    )
    result = json.loads((out / "result.json").read_text())["outputs"]
    report = (out / "report.md").read_text()
    return proc, result, report, out


def test_figure2_printed_median_transcription():
    assert presets.MEDIAN_M_VALUE == 4.66


def test_manifest_matches_presets():
    spec = MANIFEST["inputs"][0]
    assert spec["key"] == presets.INPUT_KEY
    assert spec["unit"] == presets.INPUT_UNIT == "1"
    assert spec["range"] == list(presets.INPUT_RANGE)
    assert spec["accept"] == {}  # No beta-value or percent conversion.
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert MANIFEST["inputs_status"] == "draft"


@pytest.mark.parametrize("value,side", [
    (4.5, "below_printed_median"),
    (4.8, "above_printed_median"),
    (4.66, "at_printed_median_unassigned"),
])
def test_synthetic_comparisons(tmp_path, value, side):
    proc, result, report, out = run_report(tmp_path, f"cg05917797 M-value,{value},1\n")
    assert proc.returncode == 0, proc.stderr
    assert result["median_comparison"]["value"] == side
    assert result["cg05917797_m_value"]["value"] == value
    assert set(result) == {o["key"] for o in MANIFEST["outputs"]}
    assert not (out / "problems.json").exists()
    assert report.index("## 论文卡片") < report.index("## 个人读出")
    assert presets.BOUNDARY in report and "边界：" in report
    assert "预印本，未经同行评审" in report
    assert "不表示改变甲基化就能改变痴呆风险" in report
    if value == 4.66:
        assert "不归入图中的任何一组" in report


@pytest.mark.parametrize("rows,kind", [
    ("cg05917797 M-value,4.8,%\n", "unit"),
    ("cg05917797 M-value,100,1\n", "range"),
    ("cg05917797 M-value,NaN,1\n", "parse"),
    ("cg05917797 M-value,inf,1\n", "parse"),
    ("cg05917797 M-value,not-a-number,1\n", "parse"),
    ("cg05917797 beta-value,0.96,1\n", "missing"),
    ("cg05917797,0.96,1\n", "missing"),
    ("cg05917797甲基化M值,4.8,\n", "unit_missing"),
    ("", "missing"),
])
def test_invalid_measurements_exit_three(tmp_path, rows, kind):
    proc, result, report, out = run_report(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert kind in {p["kind"] for p in problems}
    assert all(v["value"] is None for v in result.values())
    assert "## 个人读出" not in report
    assert "## 论文卡片" in report and presets.BOUNDARY in report


def test_optional_population_context(tmp_path):
    proc, result, report, _ = run_report(
        tmp_path, "cg05917797甲基化M值,4.8,1\n", ["--age", "50", "--sex", "male"])
    assert proc.returncode == 0
    assert "年龄不在" in report and "女性" in report
    assert result["median_comparison"]["value"] == "above_printed_median"


def test_invalid_age_and_sex_exit_three(tmp_path):
    proc, result, _, out = run_report(
        tmp_path, "cg05917797 M-value,4.8,1\n", ["--age", "not-an-age", "--sex", "typo"])
    assert proc.returncode == 3
    assert all(v["value"] is None for v in result.values())
    assert {p["key"] for p in json.loads((out / "problems.json").read_text())["problems"]} >= {"age", "sex"}


def test_reused_directory_clears_stale_outputs(tmp_path):
    assert run_report(tmp_path, "cg05917797 M-value,4.8,1\n")[0].returncode == 0
    proc, result, _, _ = run_report(tmp_path, "")
    assert proc.returncode == 3
    assert all(v["value"] is None for v in result.values())
    proc, _, _, out = run_report(tmp_path, "cg05917797 M-value,4.5,1\n")
    assert proc.returncode == 0 and not (out / "problems.json").exists()


def test_missing_measurement_file_exit_three(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run([
        sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--measurements", str(tmp_path / "not_present.csv"), "--out", str(out),
    ], capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert problems[0]["kind"] == "file"
    outputs = json.loads((out / "result.json").read_text())["outputs"]
    assert all(v["value"] is None for v in outputs.values())
