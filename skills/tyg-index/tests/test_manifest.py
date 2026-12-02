"""Draft: no printed individual glucose/TG -> TyG example in pp. 299–304.

Tables 1–2 contain group means, not paired individual examples. Figure 1
prints 4.65 on an incompatible scale. These are software/contract tests,
not a claim that a paper example was reproduced; no fitted correction.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
VALID = "marker,value,unit\nFPG,100,mg/dL\nTG,150,mg/dL\n"


def run_report(tmp_path, data=VALID, age="40", fasting="12", targets=None):
    labs = tmp_path / "labs.csv"
    labs.write_text(data)
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(labs), "--out", str(out)]
    for flag, value in [("--age", age), ("--fasting-hours", fasting)]:
        if value is not None:
            args += [flag, value]
    if targets is not None:
        path = tmp_path / "targets.csv"
        path.write_text(targets)
        args += ["--targets", str(path)]
    return subprocess.run(args, capture_output=True, text=True), out


def test_manifest_and_printed_formula_contract():
    from presets import INPUTS, DIVISOR, REPORTED_CUTOFF
    manifest = json.loads((ROOT / "skill.json").read_text())
    assert {x["key"]: (x["unit"], tuple(x["range"])) for x in manifest["inputs"]} == INPUTS
    assert DIVISOR == 2  # Definitions, p. 300: division INSIDE the natural log.
    assert REPORTED_CUTOFF == 4.65  # Figure 1, p. 302: documented, NEVER applied.
    assert manifest["validation"]["status"] == "draft"
    assert manifest["inputs_status"] == "draft"


def test_literal_formula_without_diagnostic_classification(tmp_path):
    run, out = run_report(tmp_path)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    # Synthetic fixture: algebraic contract check, not a printed patient.
    assert result["tyg_literal_index"]["value"] == pytest.approx(math.log(100 * 150 / 2))
    assert result["classification_status"]["value"] == "withheld_formula_cutoff_mismatch"
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "未复现" in report and "不使用 4.65" in report
    assert "边界:" in report and "不能据此开始或停止用药" in report
    assert "患病概率" in report


@pytest.mark.parametrize("old,new", [
    ("150,mg/dL", "150,U/L"), ("100,mg/dL", "900,mg/dL"),
    ("150,mg/dL", "0,mg/dL"), ("100,mg/dL", "nan,mg/dL"),
    ("150,mg/dL", "150,"), ("TG,150,mg/dL\n", ""),
    ("FPG,100,mg/dL", "FPG,5,mg/dL"),
    ("TG,150,mg/dL", "TG,150,mg/dL\nTG,200,mg/dL"),
])
def test_bad_measurements_exit_three(tmp_path, old, new):
    run, out = run_report(tmp_path, VALID.replace(old, new))
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "边界:" in report
    assert "## 你的结果" not in report


@pytest.mark.parametrize("age,fasting", [(None,"12"), ("17","12"),
    ("66","12"), ("nan","12"), ("40",None), ("40","8"), ("40","bad")])
def test_missing_or_invalid_context(tmp_path, age, fasting):
    run, out = run_report(tmp_path, age=age, fasting=fasting)
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()


def test_units_and_stale_outputs(tmp_path):
    # Conversion factors are an input convention, not fitted model constants.
    data = "项目,结果,单位\n空腹血糖,5,mmol/L\n甘油三酯,2,mmol/L\n"
    run, out = run_report(tmp_path, data)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["tyg_literal_index"]["value"] == pytest.approx(math.log((5 * 18.016) * (2 * 88.57) / 2))
    run, out = run_report(tmp_path, age=None)
    assert run.returncode == 3 and not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    run, out = run_report(tmp_path)
    assert run.returncode == 0 and not (out / "problems.json").exists()


def test_targets_are_only_mathematical_scenarios(tmp_path):
    run, out = run_report(tmp_path, targets="marker,value,unit\nTG,75,mg/dL\nFPG,90,mg/dL\n")
    assert run.returncode == 0, run.stderr
    scenario = json.loads((out / "levers.json").read_text())
    assert scenario["targets"]["tyg_literal_delta"] == pytest.approx(math.log(0.5 * 0.9))
    slopes = {row["key"]: row["score_per_unit"] for row in scenario["sensitivity"]}
    assert slopes["fasting_glucose_mg_dl"] == pytest.approx(1 / 100)
    assert slopes["fasting_triglycerides_mg_dl"] == pytest.approx(1 / 150)
    for row in scenario["levers"]:
        assert row["tyg_literal_delta"] == pytest.approx(math.log(row["to"] / row["from"]))
    assert "胰岛素抵抗改善" in scenario["note_zh"]


@pytest.mark.parametrize("target", ["TG,0,mg/dL", "TG,2,U/L", "age,30,a", "unknown,2,1", ""])
def test_invalid_targets_exit_three(tmp_path, target):
    run, out = run_report(tmp_path, targets="marker,value,unit\n" + target + "\n")
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists() and not (out / "result.json").exists()


def test_missing_file_exit_three(tmp_path):
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--measurements", str(tmp_path / "missing.csv"), "--age", "40", "--fasting-hours", "12", "--out", str(out)])
    assert run.returncode == 3 and (out / "problems.json").exists()
