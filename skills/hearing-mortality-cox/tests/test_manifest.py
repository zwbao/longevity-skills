"""Tests written before implementation; expected HRs are printed in Table S4.

The profiles are synthetic fixtures, not printed patient examples. These tests
check single-term contrasts, not independent validation of a complete profile.
Consequently validation remains draft.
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


def profile():
    return dict(pta_db_hl=30, age=60, male=0, college=0, stroke=0,
                diabetes=0, hypertension=0, angina=0, smoking_status=0,
                bmi=25, noise_exposure=0, hearing_aid=0)


@pytest.mark.parametrize("key,value,expected", [
    ("pta_db_hl", 31, (1.015, 1.010)),
    ("age", 61, (1.040, 1.109)),
    ("male", 1, (1.386, 1.722)),
    ("college", 1, (1.056, 0.937)),
    ("stroke", 1, (1.573, 1.768)),
    ("diabetes", 1, (1.404, 1.434)),
    ("hypertension", 1, (0.989, 1.231)),
    ("angina", 1, (1.207, 1.649)),
    ("smoking_status", 1, (1.757, 1.764)),
    ("smoking_status", 2, (1.099, 1.013)),
    ("bmi", 26, (0.993, 0.997)),
    ("noise_exposure", 1, (0.949, 0.935)),
    ("hearing_aid", 1, (0.905, 0.850)),
])
def test_printed_s4_single_term_hr(key, value, expected):
    # Supplement Table 4, appendix p13: All-Cause / CVD-Related Mortality.
    actual = report.evaluate(dict(profile(), **{key: value}), profile())
    assert (actual["all_cause_hr"], actual["cvd_hr"]) == pytest.approx(expected, abs=1e-12)


def test_manifest_matches_presets():
    manifest = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in manifest["inputs"]}
    for key, unit in presets.INPUT_UNITS.items():
        assert specs[key]["unit"] == unit
        assert specs[key]["range"] == list(presets.INPUT_RANGES[key])
    assert manifest["validation"]["status"] == "draft"


def run_cli(tmp_path, changes=None, targets=None, extra=()):
    values = profile()
    rows = {k: v for k, v in values.items() if k not in ("age", "male")}
    rows.update({"reference_" + k: v for k, v in values.items()})
    rows.update(changes or {})
    path = tmp_path / "input.csv"
    with path.open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["marker", "value", "unit"])
        for key, value in rows.items():
            if value is None:
                continue
            if isinstance(value, tuple):
                writer.writerow([key, *value])
            else:
                writer.writerow([key, value, presets.INPUT_UNITS[key]])
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(path), "--age", "60", "--sex", "male",
            "--out", str(tmp_path / "out")]
    if targets is not None:
        target = tmp_path / "targets.csv"
        target.write_text("marker,value,unit\n" + targets)
        args += ["--targets", str(target)]
    return subprocess.run(args + list(extra), capture_output=True, text=True)


def test_normal_output_and_targets(tmp_path):
    done = run_cli(tmp_path, {"reference_male": 1}, "hearing_aid,1,1\n")
    assert done.returncode == 0, done.stderr
    out = tmp_path / "out"
    results = json.loads((out / "result.json").read_text())["outputs"]
    assert results["all_cause_hr"]["value"] == 1
    assert results["cvd_hr"]["value"] == 1
    levers = json.loads((out / "levers.json").read_text())
    assert levers["schema"] == "longevity-levers/1"
    assert levers["targets"]["outputs"]["all_cause_hr"] == pytest.approx(0.905)
    assert levers["targets"]["outputs"]["cvd_hr"] == pytest.approx(0.850)
    assert len(levers["sensitivity"]) == len(profile())
    declared = {s["key"] for s in json.loads((ROOT / "skill.json").read_text())["inputs"]}
    assert {s["key"] for s in levers["sensitivity"]} <= declared
    assert len(levers["levers"]) == 1
    text = (out / "report.md").read_text()
    assert text.index("## 论文卡片") < text.index("## 情境比较")
    assert "边界：" in text and report.BOUNDARY in text
    assert "暂定" in text and "目标情境" in text
    assert "参照" in text and "绝对死亡概率" in text


@pytest.mark.parametrize("changes,targets,extra", [
    ({"pta_db_hl": (30, "dB SPL")}, None, ()),
    ({"pta_db_hl": 121}, None, ()),
    ({"pta_db_hl": 19}, None, ()),
    ({"bmi": None}, None, ()),
    ({"reference_age": None}, None, ()),
    ({"college": 0.5}, None, ()),
    ({"smoking_status": 1.5}, None, ()),
    ({"diabetes": "nan"}, None, ()),
    ({"reference_male": 2}, None, ()),
    ({"bmi": (25, "kg")}, None, ()),
    ({}, "bmi,500,kg/m^2\n", ()),
    ({}, "reference_bmi,24,kg/m^2\n", ()),
    ({}, "stroke,0,1\n", ()),
    ({}, "unknown,1,1\n", ()),
    ({}, "", ()),
    ({}, None, ("--age", "abc")),
    ({}, None, ("--age", "nan")),
    ({}, None, ("--sex", "unknown")),
])
def test_input_errors_exit_three(tmp_path, changes, targets, extra):
    assert run_cli(tmp_path).returncode == 0
    done = run_cli(tmp_path, changes, targets, extra)
    assert done.returncode == 3, done.stderr
    out = tmp_path / "out"
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    text = (out / "report.md").read_text()
    assert "论文卡片" in text and "这次没有计算" in text
    assert "全因死亡相对危险比：" not in text


def test_multiple_contrasts_factorize_and_reverse():
    ref = profile()
    current = dict(ref, male=1, hearing_aid=1, smoking_status=2)
    forward = report.evaluate(current, ref)
    reverse = report.evaluate(ref, current)
    # Algebraic checks, not paper validation examples.
    assert forward["all_cause_hr"] == pytest.approx(1.386 * 0.905 * 1.099)
    for key in forward:
        assert forward[key] * reverse[key] == pytest.approx(1)
