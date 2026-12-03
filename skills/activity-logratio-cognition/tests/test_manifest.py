"""Printed coefficients are transcription checks, NOT a printed prediction example.

The article and Supplementary Table 1 contain no daily inputs with predicted
outputs. Mathematical identities below only test implementation behavior;
validation must remain draft.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


def test_printed_coefficient_transcription():
    # Table 3, MVPA to low-lipa: Global, Memory, Executive, Language.
    assert list(presets.COEFFICIENTS["model1"].values()) == [0.137, 0.113, 0.150, 0.088]
    # Supplementary Table 1, MVPA to Low-LIPA, coef columns.
    assert list(presets.COEFFICIENTS["model2"].values()) == [0.1118, 0.0939, 0.1229, 0.0626]
    # A coefficient is the change per unit ALR. This checks the multiplication
    # path, not a paper-provided personal time-series prediction.
    assert list(report.association_delta(1).values()) == [
        0.137, 0.113, 0.150, 0.088, 0.1118, 0.0939, 0.1229, 0.0626]


def test_manifest_contract():
    manifest = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in manifest["inputs"] if s["from"] == "measurements"}
    assert set(specs) == set(presets.KEYS)
    assert all(s["unit"] == presets.UNIT for s in specs.values())
    assert all(s["range"] == [presets.MIN_POSITIVE_MINUTES, presets.DAY_MINUTES] for s in specs.values())
    assert all(s["accept"] == {"h": 60, "s": 1 / 60} for s in specs.values())
    assert manifest["validation"]["status"] == "draft"
    assert manifest["inputs_status"] == "draft"


def write_csv(path, rows):
    path.write_text("day,marker,value,unit\n" + "\n".join(
        f"{day},{key},{value},{unit}" for day, key, value, unit in rows) + "\n")
    return path


def invoke(tmp_path, rows, extra=()):
    data = write_csv(tmp_path / "input.csv", rows)
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(data), "--age", "82", "--out", str(out),
                           *map(str, extra)], capture_output=True, text=True)
    return proc, out


GOOD = [("a", "MVPA", 60, "min"), ("a", "low-LIPA", 60, "min")]


@pytest.mark.parametrize("rows", [
    [("a", "MVPA", 60, "steps"), GOOD[1]],
    [("a", "MVPA", 1441, "min"), GOOD[1]],
    [GOOD[0]],
    [("a", "MVPA", 0, "min"), GOOD[1]],
    [("a", "MVPA", "NaN", "min"), GOOD[1]],
    [("a", "MVPA", 900, "min"), ("a", "low-LIPA", 900, "min")],
    GOOD + [GOOD[0]],
    [("", "MVPA", 60, "min"), GOOD[1]],
])
def test_invalid_input_exits_three_without_numbers(tmp_path, rows):
    proc, out = invoke(tmp_path, rows)
    assert proc.returncode == 3, proc.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    content = (out / "report.md").read_text()
    assert "10.1093/gerona/glag143" in content
    assert "边界" in content and "这次没有计算" in content


def test_normal_result_identity_and_unit_conversion(tmp_path):
    # Synthetic identity ln(x/x)=0, not a paper example.
    proc, out = invoke(tmp_path, [("a", "MVPA", 1, "h"), GOOD[1]])
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())
    assert result["outputs"]["current_alr"]["value"] == 0
    assert result["outputs"]["global_model1_delta"]["value"] is None


def test_daily_logs_not_log_of_average():
    # Swapping numerator/denominator each day cancels logs exactly.
    days = {"a": dict(zip(presets.KEYS, [30, 120])),
            "b": dict(zip(presets.KEYS, [240, 60]))}
    assert report.alr(days) == pytest.approx(0, abs=1e-14)
    assert not math.isclose(report.alr(days), math.log(270 / 180))


def test_reference_identity_and_targets(tmp_path):
    baseline = write_csv(tmp_path / "reference.csv", GOOD)
    target = write_csv(tmp_path / "target.csv", [("a", "MVPA", 120, "min")])
    proc, out = invoke(tmp_path, GOOD, ["--reference", baseline, "--targets", target])
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert all(result[f"{domain}_{model}_delta"]["value"] == 0
               for model in presets.COEFFICIENTS for domain in presets.DOMAINS)
    levers = json.loads((out / "levers.json").read_text())
    assert len(levers["sensitivity"]) == len(presets.KEYS)
    assert levers["targets"]["association_delta"] == levers["levers"][0]["association_delta"]
    assert all(v > 0 for v in levers["targets"]["association_delta"].values())


def test_unknown_target_day_and_stale_result_cleanup(tmp_path):
    proc, out = invoke(tmp_path, GOOD)
    assert proc.returncode == 0
    target = write_csv(tmp_path / "target.csv", [("unknown", "MVPA", 120, "min")])
    proc, out = invoke(tmp_path, GOOD, ["--targets", target])
    assert proc.returncode == 3
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()


def test_missing_file_and_age(tmp_path):
    proc, out = invoke(tmp_path, GOOD, ["--reference", tmp_path / "absent.csv"])
    assert proc.returncode == 3
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(out)], capture_output=True)
    assert proc.returncode == 3


@pytest.mark.parametrize("age", ["not-age", "nan", "75", "96"])
def test_wrong_age_exits_three(tmp_path, age):
    proc, out = invoke(tmp_path, GOOD, ["--age", age])
    assert proc.returncode == 3, proc.stderr
    assert not (out / "result.json").exists()


def test_joint_goal_valid_but_single_goal_not_feasible(tmp_path):
    current = [("a", "MVPA", 500, "min"), ("a", "low-LIPA", 500, "min")]
    target = write_csv(tmp_path / "target.csv", [("a", "MVPA", 1000, "min"), ("a", "low-LIPA", 100, "min")])
    proc, out = invoke(tmp_path, current, ["--targets", target])
    assert proc.returncode == 0, proc.stderr
    levers = json.loads((out / "levers.json").read_text())
    assert levers["levers"][0]["feasible"] is False
    assert levers["levers"][0]["association_delta"] is None
    assert levers["targets"]["association_delta"]


def test_joint_goal_exceeds_day(tmp_path):
    target = write_csv(tmp_path / "target.csv", [("a", "MVPA", 1000, "min"), ("a", "low-LIPA", 1000, "min")])
    proc, out = invoke(tmp_path, GOOD, ["--targets", target])
    assert proc.returncode == 3
    assert not (out / "levers.json").exists()
