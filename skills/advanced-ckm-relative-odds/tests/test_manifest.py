"""Written before implementation. S5 prints coefficients, not a joint example.

These one-term checks verify transcription and coding only. Their synthetic
anchor is not a paper patient; validation therefore remains draft.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


BASE = dict(age=70, sex=0, bmi_kg_m2=25, not_married=0,
            education_code=0, smoking_code=0, drinking=0)


@pytest.mark.parametrize("cohort,printed", [
    ("charls", [1.13, 2.22, 1.01, 0.74, 1.08, 1.37, 4.66, 0.80, 1.08]),
    ("clhls", [1.14, 23.22, 1.35, 0.74, 1.23, 0.81, 3.77, 0.94, 1.13]),
    ("chns", [1.19, 5.02, 0.72, 0.77, 1.02, 1.65, 6.34, 0.68, 1.22]),
])
def test_s5_printed_single_term_or(cohort, printed):
    # S5: Age; Male; Not married; Illiterate; Primary school;
    # Ever Smoking; Smoking; Drink Yes; BMI. All expected ORs are printed.
    changes = [("age", 71), ("sex", 1), ("not_married", 1),
               ("education_code", 1), ("education_code", 2),
               ("smoking_code", 1), ("smoking_code", 2),
               ("drinking", 1), ("bmi_kg_m2", 26)]
    for (key, value), expected in zip(changes, printed):
        actual = report.calculate(dict(BASE, **{key: value}), cohort, 70, 25)
        assert actual["relative_odds"] == pytest.approx(expected, abs=1e-12)


def test_manifest_matches_presets():
    m = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in m["inputs"]}
    for key, unit in presets.INPUT_UNITS.items():
        assert specs[key]["unit"] == unit
        assert specs[key]["range"] == list(presets.INPUT_RANGES[key])
    assert m["validation"]["status"] == "draft"


ROWS = "BMI,25,kg/m2\nnot_married,0,1\neducation_code,0,1\nsmoking_code,0,1\ndrinking,0,1\n"


def run_cli(tmp_path, rows=ROWS, targets=None, extra=None):
    p = tmp_path / "measurements.csv"
    p.write_text("marker,value,unit\n" + rows)
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(p), "--age", "70", "--sex", "male",
            "--cohort", "charls", "--reference-age", "70",
            "--reference-bmi", "25", "--out", str(tmp_path / "out")]
    if targets is not None:
        t = tmp_path / "targets.csv"
        t.write_text("marker,value,unit\n" + targets)
        args += ["--targets", str(t)]
    return subprocess.run(args + (extra or []), text=True, capture_output=True)


def test_result_and_report(tmp_path):
    done = run_cli(tmp_path)
    assert done.returncode == 0, done.stderr
    out = tmp_path / "out"
    result = json.loads((out / "result.json").read_text())["outputs"]
    # S5 CHARLS Male OR; synthetic other inputs cancel against reference.
    assert result["relative_odds"]["value"] == pytest.approx(2.22)
    text = (out / "report.md").read_text()
    assert text.index("论文卡片") < text.index("你的情景")
    assert report.BOUNDARY in text and "边界：" in text
    assert "参照" in text and "暂定" in text
    levers = json.loads((out / "levers.json").read_text())
    assert levers["schema"] == "longevity-levers/1"
    assert {s["key"] for s in levers["sensitivity"]} == set(BASE)


def test_targets_use_fixed_reference_and_printed_or(tmp_path):
    # Only BMI changes by one unit. Its ratio must equal S5's 1.08.
    done = run_cli(tmp_path, targets="BMI,26,kg/m2\n")
    assert done.returncode == 0, done.stderr
    d = json.loads((tmp_path / "out/levers.json").read_text())
    assert d["targets"]["relative_odds_vs_current"] == pytest.approx(1.08)
    assert d["levers"][0]["relative_odds_vs_current"] == pytest.approx(1.08)
    assert d["targets"]["outputs"]["relative_odds"] / d["current"]["relative_odds"] == pytest.approx(1.08)


@pytest.mark.parametrize("rows,targets,extra", [
    (ROWS.replace("kg/m2", "kg"), None, None),
    (ROWS.replace("BMI,25", "BMI,100"), None, None),
    (ROWS.replace("BMI,25", "BMI,nan"), None, None),
    (ROWS.replace("smoking_code,0", "smoking_code,0.5"), None, None),
    (ROWS.replace("not_married,0,1\n", ""), None, None),
    (ROWS + "bmi_kg_m2,26,kg/m2\n", None, None),
    (ROWS, "BMI,26,kg\n", None),
    (ROWS, "smoking_code,1.5,1\n", None),
    (ROWS, "age,71,a\n", None),
    (ROWS, "unknown,1,1\n", None),
    (ROWS, "", None),
    (ROWS, None, ["--age", "abc"]),
    (ROWS, None, ["--age", "64", "--cohort", "clhls"]),
    (ROWS, None, ["--reference-age", "29"]),
    (ROWS, None, ["--reference-bmi", "nan"]),
    (ROWS, None, ["--sex", "unknown"]),
    (ROWS, None, ["--cohort", "unknown"]),
    (ROWS, None, ["--measurements", "/no/such/file.csv"]),
])
def test_bad_input_exits_three_without_stale_results(tmp_path, rows, targets, extra):
    assert run_cli(tmp_path).returncode == 0
    done = run_cli(tmp_path, rows, targets, extra)
    assert done.returncode == 3, done.stderr
    out = tmp_path / "out"
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    text = (out / "report.md").read_text()
    assert "论文卡片" in text and "这次没有计算" in text
    assert "联合相对优势比：" not in text


def test_missing_arguments_exit_three(tmp_path):
    done = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(tmp_path)], capture_output=True)
    assert done.returncode == 3
    assert (tmp_path / "problems.json").exists()
