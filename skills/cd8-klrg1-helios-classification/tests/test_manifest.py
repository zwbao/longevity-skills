"""Written before implementation. Phenotypes are from Figures 1a and 5.

No complete printed donor input/output pair was found. These are categorical
source checks and software invariants, not numerical paper reproduction.
Sup Figure 1c subset 1 prints 55706 cells; subset 50 prints 409 cells and the
Discussion explicitly excludes subset 50 from A–I. The integration fixture
uses those counts in two bins only; it is not a reconstructed study donor.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_printed_figure_1_and_5_phenotypes():
    from personal_report import classify
    # Order: CD45RA, CD28, KLRG1, Helios. n/p are lab negative/positive.
    expected = {
        "ppnn": "A", "ppnp": "A", "pppn": "B", "pppp": "C",
        "npnn": "D", "npnp": "D", "nppn": "E", "nppp": "F",
        "nnnn": "G", "nnpn": "G", "pnnn": "H", "pnpn": "H",
        "pnnp": "I", "pnpp": "I", "nnnp": "unclassified",
        "nnpp": "unclassified",  # Sup Figure 1c subset 50 / Discussion.
    }
    for phenotype, population in expected.items():
        assert classify(phenotype) == population


def test_manifest_matches_presets():
    from presets import INPUT_KEYS, COUNT_RANGE, COUNT_UNIT
    m = json.loads((ROOT / "skill.json").read_text())
    inputs = [s for s in m["inputs"] if s["from"] == "measurements"]
    assert [s["key"] for s in inputs] == list(INPUT_KEYS)
    assert all(s["unit"] == COUNT_UNIT and s["range"] == list(COUNT_RANGE)
               and s["required"] for s in inputs)
    assert m["validation"]["status"] == "draft"


def run_report(tmp_path, change=None, drop=None, aliases=False, extra=()):
    m = json.loads((ROOT / "skill.json").read_text())
    rows = []
    for s in m["inputs"]:
        if s["from"] != "measurements" or s["key"] == drop:
            continue
        value = {"cd8_ppnn_count": "55706", "cd8_nnpp_count": "409"}.get(s["key"], "0")
        unit = "1"
        if change and s["key"] == change[0]:
            value, unit = change[1:]
        rows.append((s["aliases"][0] if aliases else s["key"], value, unit))
    source = tmp_path / "cells.csv"
    source.write_text("marker,value,unit\n" + "\n".join(",".join(r) for r in rows) + "\n")
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          "--measurements", str(source), "--out", str(out), *extra],
                         capture_output=True, text=True)
    return run, out


@pytest.mark.parametrize("aliases", [False, True])
def test_result_preserves_printed_counts_and_denominator(tmp_path, aliases):
    run, out = run_report(tmp_path, aliases=aliases)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    values = {k: v["value"] for k, v in result.items()}
    assert values["population_a_count"] == 55706
    assert values["unclassified_count"] == 409
    assert values["total_cd8_count"] == sum(values[f"population_{g}_count"] for g in "abcdefghi") + values["unclassified_count"]
    # Mathematical invariant only; no invented expected donor percentages.
    assert values["population_a_percent"] / values["unclassified_percent"] == pytest.approx(55706 / 409)
    assert values["population_a_percent"] * values["total_cd8_count"] / 100 == pytest.approx(55706)
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "边界:" in report and "未分类" in report and "暂定" in report


@pytest.mark.parametrize("value,unit", [("55706", "%"), ("-1", "1"),
                         ("1000000001", "1"), ("0.5", "1"), ("nan", "1")])
def test_invalid_input_exits_three(tmp_path, value, unit):
    run, out = run_report(tmp_path, change=("cd8_ppnn_count", value, unit))
    assert run.returncode == 3, run.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "## 你的结果" not in report
    assert "## 论文卡片" in report and "边界:" in report


def test_missing_zero_bin_is_not_assumed_zero_and_stale_result_removed(tmp_path):
    assert run_report(tmp_path)[0].returncode == 0
    run, out = run_report(tmp_path, drop="cd8_nnnn_count")
    assert run.returncode == 3
    assert not (out / "result.json").exists()
    assert any(p["kind"] == "missing" for p in json.loads((out / "problems.json").read_text())["problems"])


@pytest.mark.parametrize("extra", [("--age", "nan"), ("--age", "-1"), ("--sex", "invalid")])
def test_invalid_context(tmp_path, extra):
    assert run_report(tmp_path, extra=extra)[0].returncode == 3
