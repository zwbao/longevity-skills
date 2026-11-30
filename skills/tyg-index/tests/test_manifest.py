"""No printed individual TyG example: validation must remain draft.

Written before implementation. Table 1 prints female glucose 94.7 mg/dL,
triglycerides 162.2 mg/dL and mean TyG 4.75; male values are 95.8,
200.5 and 4.83. These are marginal group means, NOT patient examples.
Tests below check the printed equation algebraically, not against an invented
published output. Table means are never treated as expected patient scores.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
VALID = "marker,value,unit\nFPG,94.7,mg/dL\nTG,162.2,mg/dL\n"


def run_report(tmp_path, content=VALID, targets=None, age=None):
    path = tmp_path / "labs.csv"
    path.write_text(content)
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(path), "--out", str(out)]
    if targets is not None:
        target = tmp_path / "targets.csv"
        target.write_text(targets)
        args += ["--targets", str(target)]
    if age is not None:
        args += ["--age", age]
    return subprocess.run(args, capture_output=True, text=True), out


def test_manifest_and_unresolved_scale():
    from presets import INPUTS, PUBLISHED_CUTOFF
    manifest = json.loads((ROOT / "skill.json").read_text())
    assert {s["key"]: (s["unit"], tuple(s["range"])) for s in manifest["inputs"]
            if s["from"] == "measurements"} == INPUTS
    assert PUBLISHED_CUTOFF == 4.65  # Fig. 1, documentation only, not a classifier.
    assert manifest["validation"]["status"] == "draft"
    assert manifest["inputs_status"] == "draft"
    assert {x["key"] for x in manifest["outputs"]} == {"tyg_index", "interpretation_status"}


def test_printed_formula_round_trip_not_group_mean_reproduction(tmp_path):
    run, out = run_report(tmp_path)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    # Invert p.300 Definitions: exp(TyG) * 2 / TG recovers printed glucose.
    assert math.exp(result["tyg_index"]["value"]) * 2 / 162.2 == pytest.approx(94.7)
    assert result["interpretation_status"]["value"] == "scale_unresolved_no_classification"
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "4.65" in report and "不分档" in report and "仍在验证" in report
    assert "边界:" in report and "不能据此开始或停止用药" in report


@pytest.mark.parametrize("old,new", [
    ("94.7,mg/dL", "94.7,U/L"), ("162.2,mg/dL", "0,mg/dL"),
    ("94.7,mg/dL", "nan,mg/dL"), ("94.7,mg/dL", "94.7,"),
    ("162.2,mg/dL", "20000,mg/dL"), ("TG,162.2,mg/dL\n", ""),
    ("94.7,mg/dL", "5.5,mg/dL"),
])
def test_input_problems_exit_three(tmp_path, old, new):
    run, out = run_report(tmp_path, VALID.replace(old, new))
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists() and not (out / "levers.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "边界:" in report
    assert "## 你的结果" not in report


def test_alias_unit_conversion_and_stale_output(tmp_path):
    run, out = run_report(tmp_path)
    assert run.returncode == 0
    baseline = json.loads((out / "result.json").read_text())
    alternative = ("项目,结果,单位\n空腹血糖," + str(94.7 / 18.016) +
                   ",mmol/L\n甘油三酯," + str(162.2 / 88.57) + ",mmol/L\n")
    run, out = run_report(tmp_path, alternative)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())
    assert result["outputs"]["tyg_index"]["value"] == pytest.approx(baseline["outputs"]["tyg_index"]["value"])
    run, out = run_report(tmp_path, "marker,value,unit\n")
    assert run.returncode == 3 and not (out / "result.json").exists()
    run, out = run_report(tmp_path)
    assert run.returncode == 0 and not (out / "problems.json").exists()


def test_target_scenarios_and_analytic_sensitivity(tmp_path):
    # Other printed Table 1 marginal means exercise scenarios, not validation.
    run, out = run_report(tmp_path, targets="marker,value,unit\nFPG,95.8,mg/dL\nTG,200.5,mg/dL\n")
    assert run.returncode == 0, run.stderr
    data = json.loads((out / "levers.json").read_text())
    assert math.exp(data["targets"]["tyg_index"]) * 2 / 200.5 == pytest.approx(95.8)
    for row in data["levers"]:
        assert math.exp(row["tyg_delta"]) == pytest.approx(row["to"] / row["from"])
    for row in data["sensitivity"]:
        assert row["score_per_unit"] == pytest.approx(1 / row["value"])
    assert "classification" not in data["targets"]


@pytest.mark.parametrize("target", ["TG,0,mg/dL", "FPG,95.8,U/L", "unknown,2,1", ""])
def test_invalid_targets_fail(tmp_path, target):
    run, out = run_report(tmp_path, targets="marker,value,unit\n" + target + "\n")
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists() and not (out / "result.json").exists()


def test_optional_age_context_and_bad_age(tmp_path):
    run, out = run_report(tmp_path, age="70")
    assert run.returncode == 0
    assert "超出论文" in (out / "report.md").read_text()
    run, out = run_report(tmp_path, age="unknown")
    assert run.returncode == 3 and (out / "problems.json").exists()


def test_missing_file(tmp_path):
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(tmp_path / "absent.csv"), "--out", str(out)])
    assert run.returncode == 3 and (out / "problems.json").exists()
