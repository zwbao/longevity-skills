"""Input/CLI checks, NOT paper-example reproduction.

The Methods define contralateral heel-strike time minus ipsilateral heel-strike
time, but print no pair of timestamps with its result. All numeric event fixtures
below are synthetic software checks; validation must remain draft.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "skill.json").read_text())


def run_report(tmp_path, rows, extra=()):
    csv = tmp_path / "events.csv"
    csv.write_text("item,value,unit\n" + "\n".join(rows) + "\n")
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(csv), "--out", str(out), *extra],
                         capture_output=True, text=True)
    return run, out


def test_manifest_matches_presets():
    sys.path.insert(0, str(ROOT / "scripts"))
    import presets
    inputs = {x["key"]: x for x in MANIFEST["inputs"]}
    assert set(inputs) == {key for pair in presets.PAIRS.values() for key in pair} | {"age", "sex"}
    for pair in presets.PAIRS.values():
        for key in pair:
            assert inputs[key]["unit"] == "s"
            assert inputs[key]["accept"] == {"ms": 0.001}
            assert inputs[key]["range"] == list(presets.TIMESTAMP_RANGE_S)
    assert {o["key"] for o in MANIFEST["outputs"]} == {f"{p}_step_time_s" for p in presets.PAIRS}
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert not MANIFEST["validation"].get("examples")


def test_synthetic_both_paces_and_unit_conversion(tmp_path):
    run, out = run_report(tmp_path, ["自选步行起始脚跟着地时间,1000,ms",
                                   "ss_next_opposite_heel_strike_s,1.5,s",
                                   "fast_heel_strike_s,2,s",
                                   "fast_next_opposite_heel_strike_s,2.25,s"],
                          ["--age", "78", "--sex", "female"])
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    # Synthetic arithmetic checks, not quoted observations from the paper.
    assert result["ss_step_time_s"]["value"] == 0.5
    assert result["fast_step_time_s"]["value"] == 0.25
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的步时")
    assert "预印本，未经同行评审" in report and "边界:" in report
    assert "单步" in report and "衰弱诊断" in report
    assert not (out / "problems.json").exists()


def test_one_pace_is_enough_and_age_is_context(tmp_path):
    run, out = run_report(tmp_path, ["ss_heel_strike_s,0,s",
                                   "ss_next_opposite_heel_strike_s,0.5,s"], ["--age", "50"])
    assert run.returncode == 0
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["ss_step_time_s"]["value"] == 0.5
    assert result["fast_step_time_s"]["value"] is None
    assert "不在论文招募年龄范围" in (out / "report.md").read_text()


@pytest.mark.parametrize("rows", [
    [],
    ["ss_heel_strike_s,1,s"],
    ["ss_heel_strike_s,1,m", "ss_next_opposite_heel_strike_s,2,s"],
    ["ss_heel_strike_s,-1,s", "ss_next_opposite_heel_strike_s,2,s"],
    ["ss_heel_strike_s,3601,s", "ss_next_opposite_heel_strike_s,3602,s"],
    ["ss_heel_strike_s,nan,s", "ss_next_opposite_heel_strike_s,2,s"],
    ["ss_heel_strike_s,2,s", "ss_next_opposite_heel_strike_s,1,s"],
    ["ss_heel_strike_s,1,s", "ss_next_opposite_heel_strike_s,1,s"],
    ["ss_heel_strike_s,1,s", "ss_next_opposite_heel_strike_s,12,s"],
    ["自选步行起始脚跟着地时间,1,", "ss_next_opposite_heel_strike_s,2,s"],
    ["ss_heel_strike_s,1,s", "ss_next_opposite_heel_strike_s,1.5,s", "fast_heel_strike_s,2,s"],
])
def test_invalid_input_exits_three_without_results(tmp_path, rows):
    run, out = run_report(tmp_path, rows)
    assert run.returncode == 3, run.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "这次没有计算" in report and "边界:" in report and "## 论文卡片" in report


def test_reuse_directory_clears_stale_outputs(tmp_path):
    rows = ["ss_heel_strike_s,1,s", "ss_next_opposite_heel_strike_s,1.5,s"]
    assert run_report(tmp_path, rows)[0].returncode == 0
    run, out = run_report(tmp_path, [])
    assert run.returncode == 3 and not (out / "result.json").exists()
    run, out = run_report(tmp_path, rows)
    assert run.returncode == 0 and not (out / "problems.json").exists()


def test_unreadable_file_is_input_problem(tmp_path):
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(tmp_path / "missing.csv"), "--out", str(out)])
    assert run.returncode == 3
    assert (out / "problems.json").exists()
