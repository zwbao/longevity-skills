"""Printed examples precede implementation; synthetic cases test input handling only."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


def test_printed_unbounded_psychomotor_gaps():
    # Table S3: Psychomotor speed, No injury 95.8; Ten or more 86.2.
    # Table S12: Years per point 1.77.
    # Methods, printed p. 34, lines 895–897:
    # "Before bounding, mean gaps across the four bands were 7.4, 7.8, 18.7
    # and 24.4 years, and after bounding they are 9.5, 8.7, 17.3 and 20.8 years."
    # A linear transform commutes with averaging BEFORE clipping, not after.
    # Absolute tolerance 0.21 y covers rounding of mean (0.05), factor (0.005)
    # and output (0.05): worst case 0.208 y at the larger deficit.
    assert report.unbounded_gap("psychomotor_speed", 95.8) == pytest.approx(7.4, abs=0.21)
    assert report.unbounded_gap("psychomotor_speed", 86.2) == pytest.approx(24.4, abs=0.21)


def run(tmp_path, rows, age="40", sex="female", targets=None, out=None):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + "\n".join(rows) + "\n")
    out = out or tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(path), "--out", str(out)]
    if age is not None:
        args += ["--age", age]
    if sex is not None:
        args += ["--sex", sex]
    if targets is not None:
        target = tmp_path / "targets.csv"
        target.write_text("marker,value,unit\n" + "\n".join(targets) + "\n")
        args += ["--targets", str(target)]
    return subprocess.run(args, capture_output=True, text=True), out


ROWS = ["Psychomotor Speed,86.2,score", "psychomotor_speed_valid,1,1"]


def test_manifest_matches_presets():
    m = json.loads((ROOT / "skill.json").read_text())
    scores = {s["key"]: s for s in m["inputs"] if s["key"].endswith("_score")}
    assert set(scores) == {d + "_score" for d in presets.DOMAINS}
    assert len(scores) == 15
    for d, spec in presets.DOMAINS.items():
        assert scores[d + "_score"]["unit"] == "score"
        assert scores[d + "_score"]["label_zh"] == spec["label_zh"] + "标准分"
        assert scores[d + "_score"]["range"] == list(presets.SCORE_RANGE)
    assert m["validation"]["status"] == "draft"
    assert m["validation"]["gap_zh"].startswith("预印本，未经同行评审")


def test_printed_gap_in_result_json(tmp_path):
    result, out = run(tmp_path, ROWS)
    assert result.returncode == 0, result.stderr
    values = json.loads((out / "result.json").read_text())["outputs"]
    # Same printed unbounded mean example; age 40 is a synthetic CLI fixture.
    assert values["psychomotor_speed_unbounded_gap_years"]["value"] == pytest.approx(24.4, abs=0.21)
    assert values["psychomotor_speed_age_years"]["value"] == pytest.approx(
        40 + values["psychomotor_speed_gap_years"]["value"])
    text = (out / "report.md").read_text()
    assert text.index("论文卡片") < text.index("你的结果")
    assert "预印本，未经同行评审" in text and "边界" in text
    assert "全局认知" in text


@pytest.mark.parametrize("rows,age,sex", [
    (["Psychomotor Speed,86.2,ms", "psychomotor_speed_valid,1,1"], "40", "female"),
    (["Psychomotor Speed,1000,score", "psychomotor_speed_valid,1,1"], "40", "female"),
    (["Psychomotor Speed,NaN,score", "psychomotor_speed_valid,1,1"], "40", "female"),
    (["Psychomotor Speed,86.2,score"], "40", "female"),
    (["psychomotor_speed_valid,1,1"], "40", "female"),
    (["Psychomotor Speed,86.2,score", "psychomotor_speed_valid,0,1"], "40", "female"),
    (["Psychomotor Speed,86.2,score", "psychomotor_speed_valid,0.5,1"], "40", "female"),
    (["MoCA,26,score"], "40", "female"),
    ([], "40", "female"), (ROWS, None, "female"),
    (ROWS, "NaN", "female"), (ROWS, "17", "female"),
    (ROWS, "91", "female"), (ROWS, "40", "male"), (ROWS, "40", None),
])
def test_invalid_inputs_stop_without_results(tmp_path, rows, age, sex):
    result, out = run(tmp_path, rows, age, sex)
    assert result.returncode == 3, result.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    text = (out / "report.md").read_text()
    assert "论文卡片" in text and "边界" in text
    assert "你的结果" not in text


def test_bounds_and_mean_identity():
    # Bounds and reference score are printed in Methods pp. 33–34.
    for domain in presets.DOMAINS:
        assert report.calculate(domain, 100, 40)["age_years"] == 40
        assert report.calculate(domain, -100, 40)["age_years"] == 90
        assert report.calculate(domain, 200, 40)["age_years"] == 18
    assert report.calculate("simple_attention", 85.7, 40)["bound"] == "upper"
    assert report.calculate("psychomotor_speed", 100, 18)["bound"] == "none"


def test_targets_and_cleanup(tmp_path):
    result, out = run(tmp_path, ROWS, targets=["Psychomotor Speed,100,score"])
    assert result.returncode == 0, result.stderr
    lever = json.loads((out / "levers.json").read_text())
    assert lever["schema"] == "longevity-levers/1"
    assert lever["targets"]["psychomotor_speed_age_years"] == 40
    assert lever["sensitivity"][0]["unbounded_years_per_point"] == -1.77
    assert lever["levers"][0]["gap_delta_years"] < 0
    result, _ = run(tmp_path, ROWS, targets=["Reaction Time,100,score"], out=out)
    assert result.returncode == 3
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()


def test_chinese_aliases(tmp_path):
    result, out = run(tmp_path, ["精神运动速度标准分,100,score", "精神运动速度有效性,1,1"], sex="女")
    assert result.returncode == 0, result.stderr
    assert json.loads((out / "result.json").read_text())["outputs"]["psychomotor_speed_age_years"]["value"] == 40
