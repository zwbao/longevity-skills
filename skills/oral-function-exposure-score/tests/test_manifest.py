"""Paper-printed scoring checks, followed by CLI input-contract checks.

Appendix Table A3: Exposure Composite score is the sum of all Exposures
wherein ‘Exposed’ is 1 and ‘Unexposed’ is 0.
Figure A8: No Exposure (score = 0), Low Exposure (score = 1),
Medium Exposure (score = 2), and High Exposure (score = 3).
Table A3 shows all three exposures absent in No Exposure and present in High Exposure.
"""

import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
KEYS = ("eating_discomfort_exposed_binary", "food_avoidance_exposed_binary",
        "poor_fair_oral_health_binary")


def test_appendix_per_term_scores():
    from personal_report import calculate

    # Table A3 explicitly prints Exposed = 1 and Unexposed = 0.
    for exposed, expected in ((0, 0), (1, 1)):
        result = calculate(dict.fromkeys(KEYS, exposed))
        assert result["exposure_a_score"] == expected
        assert result["exposure_b_score"] == expected
        assert result["exposure_c_score"] == expected


def test_appendix_extreme_totals():
    from personal_report import calculate

    assert calculate(dict.fromkeys(KEYS, 0))["ecs_score"] == 0
    assert calculate(dict.fromkeys(KEYS, 1))["ecs_score"] == 3


def test_figure_a8_categories():
    from personal_report import classify

    for score, label in ((0, "No Exposure"), (1, "Low Exposure"),
                         (2, "Medium Exposure"), (3, "High Exposure")):
        assert classify(score) == label


def test_manifest_matches_presets():
    from presets import MEASUREMENTS

    manifest = json.loads((ROOT / "skill.json").read_text())
    actual = {s["key"]: (s["unit"], tuple(s["range"]))
              for s in manifest["inputs"] if s["from"] == "measurements"}
    assert actual == MEASUREMENTS
    assert manifest["validation"]["status"] == "draft"
    assert manifest["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert manifest["validation"]["examples"]


def run_report(tmp_path, rows=None, extra=()):
    if rows is None:
        rows = [(key, "1", "1") for key in KEYS]
    source = tmp_path / "answers.csv"
    source.write_text("marker,value,unit\n" + "\n".join(",".join(row) for row in rows) + "\n")
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(source), "--out", str(out), *extra],
                         capture_output=True, text=True)
    return run, out


def test_result_and_paper_card(tmp_path):
    run, out = run_report(tmp_path, extra=("--age", "70", "--sex", "female"))
    assert run.returncode == 0, run.stderr
    outputs = json.loads((out / "result.json").read_text())["outputs"]
    # Table A3: all exposures present in High Exposure; Figure A8: score = 3.
    assert outputs["ecs_score"]["value"] == 3
    assert outputs["ecs_category"]["value"] == "High Exposure"
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "预印本，未经同行评审" in report and "边界:" in report
    assert not (out / "problems.json").exists()


@pytest.mark.parametrize("value,unit", [("1", "mg/dL"), ("2", "1"),
                                      ("-1", "1"), ("0.5", "1"),
                                      ("nan", "1"), ("unknown", "1")])
def test_invalid_input_exits_three(tmp_path, value, unit):
    rows = [(KEYS[0], value, unit), (KEYS[1], "1", "1"), (KEYS[2], "1", "1")]
    run, out = run_report(tmp_path, rows)
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "边界:" in report
    assert "## 你的结果" not in report


def test_missing_input_and_stale_result(tmp_path):
    assert run_report(tmp_path)[0].returncode == 0
    run, out = run_report(tmp_path, [(KEYS[0], "1", "1")])
    assert run.returncode == 3
    assert not (out / "result.json").exists()
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert {p["key"] for p in problems if p["kind"] == "missing"} == set(KEYS[1:])
    assert run_report(tmp_path)[0].returncode == 0
    assert not (out / "problems.json").exists()


def test_aliases(tmp_path):
    rows = [("进食不适暴露", "0", "1"), ("Food avoidance exposure", "0", "1"),
            ("自评口腔健康差或一般", "0", "1")]
    run, out = run_report(tmp_path, rows)
    assert run.returncode == 0, run.stderr
    outputs = json.loads((out / "result.json").read_text())["outputs"]
    assert outputs["ecs_score"]["value"] == 0
    assert outputs["ecs_category"]["value"] == "No Exposure"


@pytest.mark.parametrize("extra", [("--age", "nan"), ("--age", "200"),
                                   ("--sex", "invalid")])
def test_invalid_context(tmp_path, extra):
    run, out = run_report(tmp_path, extra=extra)
    assert run.returncode == 3 and (out / "problems.json").exists()


def test_age_outside_population_warns(tmp_path):
    run, out = run_report(tmp_path, extra=("--age", "50"))
    assert run.returncode == 0
    assert "未满65岁" in (out / "report.md").read_text()
