"""Table 2 checks relative hazards, not a printed individual absolute risk.

No patient input/output pair is printed; validation remains draft. Synthetic
fixtures check algebra, input handling, regions and scenarios only.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_table2_printed_relative_hazards():
    # Table 2, Original, 4-Variable Equation:
    # Age per 10 y older 0.80; Men 1.28;
    # eGFR per 5 mL/min/1.73 m² 0.57; ACR per log increase 1.57.
    # These are rounded HRs, not predicted patient probabilities.
    from presets import linear_predictor
    base = dict(age=60, male=0, egfr_ml_min_1_73m2=30, uacr_mg_g=100)
    for key, value, expected in [
        ("age", 70, 0.80), ("male", 1, 1.28),
        ("egfr_ml_min_1_73m2", 35, 0.57),
        ("uacr_mg_g", 100 * math.e, 1.57),
    ]:
        difference = linear_predictor(dict(base, **{key: value})) - linear_predictor(base)
        assert math.exp(difference) == pytest.approx(expected, abs=0.005)


VALID = "item,value,unit\neGFR,30,mL/min/1.73m²\nUACR,100,mg/g\n"


def run_report(tmp_path, content=VALID, age="60", sex="male",
               region="non-north-america", eligible="yes", method="ckd-epi-2009", targets=None):
    labs = tmp_path / "labs.csv"
    labs.write_text(content)
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(labs), "--out", str(out)]
    for flag, value in [("--age", age), ("--sex", sex), ("--region", region),
                        ("--eligible", eligible), ("--egfr-method", method)]:
        if value is not None:
            args += [flag, value]
    if targets is not None:
        path = tmp_path / "targets.csv"
        path.write_text(targets)
        args += ["--targets", str(path)]
    return subprocess.run(args, capture_output=True, text=True), out


def test_manifest_units_and_presets():
    from presets import INPUTS
    manifest = json.loads((ROOT / "skill.json").read_text())
    for spec in manifest["inputs"]:
        if spec["key"] in INPUTS:
            assert (spec["unit"], tuple(spec["range"])) == INPUTS[spec["key"]]
    assert manifest["validation"]["status"] == "draft"
    assert manifest["inputs_status"] == "draft"


@pytest.mark.parametrize("region,survivals", [
    ("north-america", (0.9750, 0.9240)),
    ("non-north-america", (0.9832, 0.9365)),
])
def test_result_uses_appendix2_formula(tmp_path, region, survivals):
    run, out = run_report(tmp_path, region=region)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    # Synthetic case, independent direct evaluation of the printed equation;
    # no invented numeric expected risk is presented as paper validation.
    lp = (-0.2201 * (60 / 10 - 7.036) + 0.2467 * (1 - 0.5642)
          - 0.5567 * (30 / 5 - 7.222) + 0.4510 * (math.log(100) - 5.137))
    for years, s0 in zip((2, 5), survivals):
        assert result[f"kidney_failure_{years}y_pct"]["value"] == pytest.approx(
            100 * (1 - s0 ** math.exp(lp)))
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "边界:" in report and "尚未复现" in report
    assert "不能据此开始或停止用药" in report
    assert (out / "levers.json").exists()


@pytest.mark.parametrize("old,new", [
    ("100,mg/g", "100,mg/L"), ("100,mg/g", "0,mg/g"),
    ("100,mg/g", "100,"), ("100,mg/g", "nan,mg/g"),
    ("30,mL/min/1.73m²", "60,mL/min/1.73m²"),
    ("30,mL/min/1.73m²", "-1,mL/min/1.73m²"),
    ("30,mL/min/1.73m²", "30,mL/min"),
    ("UACR,100,mg/g\n", ""),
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


@pytest.mark.parametrize("kwargs", [
    {"age": None}, {"age": "nan"}, {"age": "17"}, {"age": "unknown"},
    {"sex": None}, {"sex": "unknown"}, {"region": None}, {"region": "china"},
    {"eligible": None}, {"eligible": "no"},
    {"method": None}, {"method": "ckd-epi-2021"},
])
def test_missing_or_unsupported_context(tmp_path, kwargs):
    run, out = run_report(tmp_path, **kwargs)
    assert run.returncode == 3
    assert (out / "problems.json").exists()


def test_conversions_and_stale_results(tmp_path):
    run, out = run_report(tmp_path)
    assert run.returncode == 0
    original = json.loads((out / "result.json").read_text())
    converted = f"项目,结果,单位\n估算肾小球滤过率,30,mL/min/1.73m²\n尿白蛋白/肌酐比,{100 / 8.84},mg/mmol\n"
    run, out = run_report(tmp_path, converted, sex="男")
    assert run.returncode == 0, run.stderr
    actual = json.loads((out / "result.json").read_text())
    for key in ("kidney_failure_2y_pct", "kidney_failure_5y_pct"):
        assert actual["outputs"][key]["value"] == pytest.approx(original["outputs"][key]["value"])
    run, out = run_report(tmp_path, age=None)
    assert run.returncode == 3 and not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    run, out = run_report(tmp_path)
    assert run.returncode == 0 and not (out / "problems.json").exists()


def test_targets_and_sensitivities(tmp_path):
    run, out = run_report(tmp_path, targets="item,value,unit\nUACR,50,mg/g\neGFR,35,mL/min/1.73m²\n")
    assert run.returncode == 0, run.stderr
    levers = json.loads((out / "levers.json").read_text())
    assert len(levers["levers"]) == 2
    for years in (2, 5):
        key = f"kidney_failure_{years}y_pct"
        assert levers["targets"][key] < levers["current"][key]
        for item in levers["levers"]:
            assert item[f"{key}_delta"] < 0
    slopes = {s["key"]: s for s in levers["sensitivity"]}
    assert slopes["uacr_mg_g"]["risk_2y_percentage_points_per_unit"] > 0
    assert slopes["egfr_ml_min_1_73m2"]["risk_2y_percentage_points_per_unit"] < 0
    assert not slopes["age"]["modifiable"]
    assert not slopes["male"]["modifiable"]
    assert "不是干预效果" in levers["note_zh"]


@pytest.mark.parametrize("target", [
    "UACR,0,mg/g", "UACR,50,mg/L", "eGFR,60,mL/min/1.73m²",
    "age,50,a", "unknown,1,1", "", "UACR,50,mg/g\nUACR,60,mg/g",
])
def test_invalid_targets_exit_three(tmp_path, target):
    run, out = run_report(tmp_path, targets="item,value,unit\n" + target + "\n")
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists() and not (out / "result.json").exists()


def test_missing_file_exit_three(tmp_path):
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--measurements", str(tmp_path / "absent.csv"), "--out", str(out)], capture_output=True)
    assert run.returncode == 3 and (out / "problems.json").exists()
