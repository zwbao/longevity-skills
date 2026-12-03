"""No printed individual input/output example exists in Eq. 1, Figs. 1–5,
Data S1 (Table S1, Figs. S1–S12), or Data S2. Validation remains draft.
Synthetic fixtures exercise algebra and input handling, not paper reproduction.
"""
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

VALID = """marker,value,unit
p_a_fraction|A,0.75,1
p_a_fraction|B,0.25,1
p_ab_fraction|A|A,0.4,1
p_ab_fraction|A|B,0.2,1
p_ab_fraction|B|A,0.2,1
p_ab_fraction|B|B,0.2,1
"""


def run_report(tmp_path, content=VALID, extra=()):
    source = tmp_path / "probabilities.csv"
    source.write_text(content, encoding="utf-8")
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(source), "--out", str(out), *extra],
                         capture_output=True, text=True)
    return run, out


def test_manifest_matches_presets():
    from presets import INPUTS
    manifest = json.loads((ROOT / "skill.json").read_text())
    actual = {s["key"]: (s["unit"], tuple(s["range"]))
              for s in manifest["inputs"] if s["from"] == "measurements"}
    assert actual == INPUTS
    assert manifest["inputs_status"] == manifest["validation"]["status"] == "draft"


def test_result_uses_printed_equation_not_a_printed_example(tmp_path):
    run, out = run_report(tmp_path)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    # Literal Eq. (1) on synthetic data; no invented reference entropy number.
    expression = -(0.75 * (0.4 * math.log(0.4) + 0.2 * math.log(0.2))
                   + 0.25 * (0.2 * math.log(0.2) + 0.2 * math.log(0.2)))
    assert result["spatial_entropy_nats"]["value"] == pytest.approx(expression)
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "边界:" in report and "尚未复现" in report
    assert "不能据此开始或停止用药" in report


@pytest.mark.parametrize("old,new", [
    ("0.75,1", "0.75,mg/dL"), ("0.75,1", "1.75,1"),
    ("0.75,1", "nan,1"), ("0.75,1", "inf,1"),
    ("0.75,1", "0.75,"), ("0.75,1", ",1"),
    ("p_a_fraction|B,0.25,1\n", ""),
    ("p_ab_fraction|B|B,0.2,1\n", ""),
    ("p_ab_fraction|B|A,0.2,1", "p_ab_fraction|B|A,0.3,1"),
    ("p_a_fraction|B,0.25,1", "p_a_fraction|B,0.15,1"),
    ("p_ab_fraction|B|B,0.2,1", "p_ab_fraction|B|B,0.1,1"),
    ("p_ab_fraction|A|A", "p_ab_fraction|A|C"),
    ("p_a_fraction|A", "unknown|A"),
])
def test_bad_input_stops_without_result(tmp_path, old, new):
    run, out = run_report(tmp_path, VALID.replace(old, new))
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "边界:" in report
    assert "## 你的结果" not in report


def test_percent_aliases_and_stale_output(tmp_path):
    run, out = run_report(tmp_path)
    baseline = json.loads((out / "result.json").read_text())
    alternative = VALID.replace("p_a_fraction", "全脑社区占比").replace("p_ab_fraction", "相邻配对比例")
    for old, new in [("0.75,1", "75,%"), ("0.25,1", "25,%"),
                     ("0.4,1", "40,%"), ("0.2,1", "20,%")]:
        alternative = alternative.replace(old, new)
    run, out = run_report(tmp_path, alternative)
    assert run.returncode == 0, run.stderr
    actual = json.loads((out / "result.json").read_text())
    assert actual["outputs"]["spatial_entropy_nats"]["value"] == pytest.approx(
        baseline["outputs"]["spatial_entropy_nats"]["value"])
    run, out = run_report(tmp_path, "marker,value,unit\n")
    assert run.returncode == 3 and not (out / "result.json").exists()
    run, out = run_report(tmp_path)
    assert run.returncode == 0 and not (out / "problems.json").exists()


def test_zero_probability_and_community_relabeling():
    from personal_report import entropy
    weights = {"A": 0.75, "B": 0.25}
    pairs = {("A", "A"): 0.6, ("A", "B"): 0.0,
             ("B", "A"): 0.0, ("B", "B"): 0.4}
    original = entropy(weights, pairs)
    renamed_weights = {"B": 0.75, "A": 0.25}
    rename = {"A": "B", "B": "A"}
    renamed_pairs = {(rename[a], rename[b]): p for (a, b), p in pairs.items()}
    assert math.isfinite(original)
    assert original == pytest.approx(entropy(renamed_weights, renamed_pairs))


@pytest.mark.parametrize("content", [
    VALID.replace("0.75,1", "0.75,1,extra"),
    VALID.replace("marker,value,unit", "marker,value,value"),
    VALID.replace("0.75,1", '"unterminated'),
    VALID.replace("p_a_fraction|A", "p_a_fraction|"),
    VALID.replace("0.75,1", "0,1"),
])
def test_malformed_csv_or_identifiers(tmp_path, content):
    run, out = run_report(tmp_path, content)
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists() and not (out / "result.json").exists()


def test_duplicate_measurement_rejected(tmp_path):
    run, out = run_report(tmp_path, VALID + "p_a_fraction|A,0.75,1\n")
    assert run.returncode == 3 and (out / "problems.json").exists()


def test_missing_file_and_optional_profile(tmp_path):
    run, out = run_report(tmp_path, extra=("--age", "unknown"))
    assert run.returncode == 3
    run, out = run_report(tmp_path, extra=("--sex", "unknown"))
    assert run.returncode == 3
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(tmp_path / "absent.csv"), "--out", str(out)],
                         capture_output=True, text=True)
    assert run.returncode == 3 and not (out / "result.json").exists()
