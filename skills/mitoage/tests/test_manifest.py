"""No published subject input/output pair exists: validation stays draft.

Expectations below are printed coefficients (Supplementary Data 1, MitoAge
G2:G28), not invented subject predictions. Zero and unit vectors are explicitly
synthetic algebra checks, NOT examples from the paper.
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


def manifest():
    return json.loads((ROOT / "skill.json").read_text())


def fixture(path, value=0):
    path.write_text("marker,value,unit\n" + "".join(
        f"{key},{value},1\n" for key in presets.WEIGHTS))
    return path


def run(path, out, sex="female", age="54", targets=None):
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
           "--measurements", str(path), "--out", str(out)]
    if sex is not None:
        cmd += ["--sex", sex]
    if age is not None:
        cmd += ["--age", age]
    if targets is not None:
        cmd += ["--targets", str(targets)]
    return subprocess.run(cmd, capture_output=True, text=True)


def test_printed_constants_and_manifest():
    # Full-precision XLSX cells, and Table 2's rounded intercept/sex effect.
    assert presets.INTERCEPT == 7.4965377585326696
    assert presets.MALE_WEIGHT == -0.120048854106948
    assert round(presets.INTERCEPT, 3) == 7.497
    assert round(presets.MALE_WEIGHT, 2) == -0.12
    assert len(presets.WEIGHTS) == 25
    assert presets.WEIGHTS["s2578_67_ln_rfu"] == -0.43300573363745898
    with (ROOT / "data/coefficients.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert list(presets.WEIGHTS.values()) == [float(r["Weight"]) for r in rows[:25]]
    m = manifest()
    specs = [s for s in m["inputs"] if s["from"] == "measurements"]
    assert [s["key"] for s in specs] == list(presets.WEIGHTS)
    assert all(s["unit"] == presets.INPUT_UNIT and s["range"] == list(presets.INPUT_RANGE) for s in specs)
    assert m["validation"]["status"] == m["inputs_status"] == "draft"


def test_synthetic_zero_vector_returns_printed_intercept(tmp_path):
    # Artificial ln(RFU)=0 vector; no claim that a participant had these inputs.
    out = tmp_path / "out"
    process = run(fixture(tmp_path / "in.csv"), out)
    assert process.returncode == 0, process.stderr
    result = json.loads((out / "result.json").read_text())
    assert result["outputs"]["mitoage_score"]["value"] == 7.4965377585326696
    text = (out / "report.md").read_text()
    assert text.index("论文卡片") < text.index("本次结果")
    assert "仍在验证" in text and presets.BOUNDARY in text


def test_synthetic_sex_difference_and_sensitivity_are_printed_weights(tmp_path):
    x = dict.fromkeys(presets.WEIGHTS, 0.0)
    assert report.compute(x, "male") - report.compute(x, "female") == pytest.approx(-0.120048854106948)
    targets = tmp_path / "targets.csv"
    targets.write_text("marker,value,unit\ns2578_67_ln_rfu,1,1\n")
    out = tmp_path / "out"
    assert run(fixture(tmp_path / "in.csv"), out, targets=targets).returncode == 0
    levers = json.loads((out / "levers.json").read_text())
    assert levers["sensitivity"][0]["score_per_unit"] == -0.43300573363745898
    assert levers["levers"][0]["mitoage_score_delta"] == pytest.approx(-0.43300573363745898)
    assert levers["targets"]["mitoage_score_delta"] == pytest.approx(-0.43300573363745898)


@pytest.mark.parametrize("change,kind", [
    ("unit", "unit"), ("range", "range"), ("missing", "missing"),
    ("nan", "parse"), ("duplicate", "duplicate"), ("unit_missing", "unit_missing"),
])
def test_invalid_input_exit3_and_remove_stale_results(tmp_path, change, kind):
    path = fixture(tmp_path / "in.csv")
    out = tmp_path / "out"
    assert run(path, out).returncode == 0
    lines = path.read_text().splitlines()
    if change == "unit":
        lines[1] = "s2578_67_ln_rfu,10,RFU"
    elif change == "range":
        lines[1] = "s2578_67_ln_rfu,1000,1"
    elif change == "missing":
        del lines[1]
    elif change == "nan":
        lines[1] = "s2578_67_ln_rfu,NaN,1"
    elif change == "duplicate":
        lines.append("s2578_67_ln_rfu,1,1")
    else:
        lines[1] = "MCP-1,0,"
    path.write_text("\n".join(lines) + "\n")
    assert run(path, out).returncode == 3
    assert kind in {p["kind"] for p in json.loads((out / "problems.json").read_text())["problems"]}
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    text = (out / "report.md").read_text()
    assert "论文卡片" in text and presets.BOUNDARY in text
    assert "本次结果" not in text


@pytest.mark.parametrize("sex,age", [(None, "54"), ("unknown", "54"), ("female", "NaN"), ("male", "old"), ("male", "150")])
def test_bad_profile_exit3(tmp_path, sex, age):
    assert run(fixture(tmp_path / "in.csv"), tmp_path / "out", sex, age).returncode == 3


def test_unreadable_input_and_targets_exit3(tmp_path):
    out = tmp_path / "out"
    assert run(tmp_path / "absent.csv", out).returncode == 3
    assert run(fixture(tmp_path / "in.csv"), out, targets=tmp_path / "absent.csv").returncode == 3


@pytest.mark.parametrize("row", ["sex,1,1", "MCP-1,100,RFU", "typo,1,1", "MCP-1,NaN,1"])
def test_bad_targets_exit3(tmp_path, row):
    targets = tmp_path / "targets.csv"
    targets.write_text("marker,value,unit\n" + row + "\n")
    assert run(fixture(tmp_path / "in.csv"), tmp_path / "out", targets=targets).returncode == 3


def test_alias_and_age_context_do_not_change_formula(tmp_path):
    path = fixture(tmp_path / "in.csv")
    path.write_text(path.read_text().replace("s2578_67_ln_rfu", "MCP-1"))
    out = tmp_path / "out"
    assert run(path, out, age="100").returncode == 0
    assert "超出研究实际年龄范围" in (out / "report.md").read_text()
    assert json.loads((out / "result.json").read_text())["outputs"]["mitoage_score"]["value"] == 7.4965377585326696
    assert run(path, out, age=None).returncode == 0


def test_recovery_clears_problems(tmp_path):
    path = fixture(tmp_path / "in.csv")
    out = tmp_path / "out"
    assert run(path, out, sex=None).returncode == 3
    assert run(path, out).returncode == 0
    assert not (out / "problems.json").exists()
