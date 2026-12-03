"""Printed examples: Ward et al. (2026), Discussion and Figure 2/Table 3.

These are threshold classifications of printed controls, not predictions of AD.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from personal_report import classify
from presets import CONFIGS, PRS_KEY, PRS_RANGE, PRS_UNIT


def test_printed_amr_control():
    # Discussion: "0.561 observed PRS compared to the 0.543 threshold";
    # the surrounding sentence identifies this as an AMR control with extreme PRS.
    result = classify("AMR", 0.561)
    assert result["prs_z"] == 0.561
    assert result["threshold_z"] == 0.543
    assert result["threshold_category"] == "at_or_above_printed_threshold"


def test_printed_eas_control():
    # Discussion: "0.466 compared to an extreme threshold of 0.398".
    result = classify("EAS", 0.466)
    assert result["prs_z"] == 0.466
    assert result["threshold_z"] == 0.398
    assert result["threshold_category"] == "at_or_above_printed_threshold"


def test_manifest_matches_presets():
    manifest = json.loads((ROOT / "skill.json").read_text())
    spec = next(s for s in manifest["inputs"] if s["key"] == PRS_KEY)
    assert spec["unit"] == PRS_UNIT
    assert spec["range"] == list(PRS_RANGE)
    assert manifest["validation"]["status"] == "draft"
    assert manifest["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert len(manifest["validation"]["examples"]) == 2


def run_report(tmp_path, value="0.466", unit="1", ancestry="EAS", **replace):
    csv = tmp_path / "prs.csv"
    csv.write_text(f"marker,value,unit\n{PRS_KEY},{value},{unit}\n")
    args = {"--measurements": str(csv), "--age": "72", "--ancestry": ancestry,
            "--score-config": CONFIGS[ancestry]["id"],
            "--standardization": "study-matched", "--apoe": "e33",
            "--out": str(tmp_path / "out")}
    args.update(replace)
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py")]
    for key, val in args.items():
        if val is not None:
            cmd.extend([key, val])
    return subprocess.run(cmd, capture_output=True, text=True), tmp_path / "out"


def test_normal_cli_printed_value_and_boundary(tmp_path):
    process, out = run_report(tmp_path)
    assert process.returncode == 0, process.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["threshold_z"]["value"] == 0.398
    assert result["threshold_category"]["value"] == "at_or_above_printed_threshold"
    assert result["apoe_diplotype"]["value"] == "e33"
    report = (out / "report.md").read_text()
    assert report.startswith("## 论文卡片")
    assert "边界：" in report and "不是个人患病概率" in report
    assert "不能据此开始或停止用药" in report
    assert "0.923" not in report  # cohort precision is not a personal output


@pytest.mark.parametrize("kwargs", [
    {"unit": "%"}, {"unit": "mg/dL"}, {"value": "21"}, {"value": "nan"},
    {"value": ""}, {"--measurements": None}, {"--age": None}, {"--age": "abc"},
    {"--age": "nan"}, {"--ancestry": "SAS"}, {"--score-config": "commercial-prs"},
    {"--score-config": CONFIGS["AFR"]["id"]}, {"--standardization": None},
    {"--standardization": "cohort-z"}, {"--apoe": "e35"}, {"--sex": "unknown"},
])
def test_bad_inputs_exit_three_without_result(tmp_path, kwargs):
    process, out = run_report(tmp_path, **kwargs)
    assert process.returncode == 3, process.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert report.startswith("## 论文卡片")
    assert "这次没有计算" in report
    assert "你的标准化 PRS" not in report


def test_reused_output_removes_stale_success(tmp_path):
    process, out = run_report(tmp_path)
    assert process.returncode == 0
    process, out = run_report(tmp_path, value="bad")
    assert process.returncode == 3
    assert not (out / "result.json").exists()
    process, out = run_report(tmp_path)
    assert process.returncode == 0
    assert not (out / "problems.json").exists()


def test_aliases_and_age_outside_study(tmp_path):
    csv = tmp_path / "alias.csv"
    csv.write_text("项目,结果,单位\n标准化多基因风险评分,0.466,1\n")
    process, out = run_report(tmp_path, **{"--measurements": str(csv), "--age": "40"})
    assert process.returncode == 0
    assert "低于研究纳入年龄" in (out / "report.md").read_text()


def test_figure_two_inclusive_cutoff():
    # Figure 2 explicitly prints EUR threshold >=0.619.
    assert classify("EUR", 0.619)["threshold_category"] == "at_or_above_printed_threshold"
    assert classify("EUR", 0.618)["threshold_category"] == "below_printed_threshold"


def test_table_three_all_cutoffs():
    # Table 3, Optimal Z-score threshold column, in printed ancestry order.
    assert [CONFIGS[a]["cutoff"] for a in ("AMR", "AFR", "EAS", "EUR")] == [0.543, 0.485, 0.398, 0.619]
