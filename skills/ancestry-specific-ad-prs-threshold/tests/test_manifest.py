"""Printed S21 threshold lookup and Figure 6 inclusive boundary, written first.

These reproduce the published lookup/rule, not a genotype-to-PRS calculation
or a clinical validation. Expected cutoffs are transcribed from S21 E6:E9.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())


@pytest.mark.parametrize("ancestry,model,cutoff", [
    ("AFR", "prs11", -0.217),
    ("AMR", "prs12", -0.103),
    ("EAS", "prs13", -0.146),
    ("EUR", "prs14", -0.082),
])
def test_s21_printed_threshold_lookup(ancestry, model, cutoff):
    assert report.lookup(ancestry, model)["threshold"] == cutoff
    # The paper defines PRS >= cutoff; these are boundary-rule checks.
    assert report.classify(cutoff, ancestry, model)["prs_group"] == "at_or_above_threshold"
    assert report.classify(math.nextafter(cutoff, -math.inf), ancestry, model)["prs_group"] == "below_threshold"


def test_figure6_printed_equality_rule():
    # Figure 6: "PRS < -0.082; orange: above threshold, PRS ≥ -0.082"
    result = report.classify(-0.082, "EUR", "prs14")
    assert result["threshold_score"] == -0.082
    assert result["prs_group"] == "at_or_above_threshold"


def provenance():
    return {
        "ancestry": "EUR", "model_id": "prs14", "gwas": "Kunkle et al., 2019",
        "algorithm": "LDpred2 no sparse", "hyperparameters": {"p": 0.056, "h2": 0.07},
        "score_scale": "paper_reference_standardized",
        "matches_paper_processing": True,
        "source_note": "Synthetic test fixture for the printed Figure 6 boundary; not a patient.",
    }


def run(tmp_path, rows="prs_z_score,-0.082,score\n", metadata=None, extra=None):
    path = tmp_path / "measurements.csv"
    path.write_text("marker,value,unit\n" + rows)
    source = tmp_path / "provenance.json"
    source.write_text(json.dumps(provenance() if metadata is None else metadata))
    return subprocess.run([
        sys.executable, str(ROOT / "scripts/personal_report.py"),
        "--measurements", str(path), "--provenance", str(source),
        "--age", "70", "--out", str(tmp_path / "out"), *(extra or []),
    ], text=True, capture_output=True)


def outputs(tmp_path):
    return json.loads((tmp_path / "out/result.json").read_text())["outputs"]


def test_manifest_matches_presets():
    assert {x["key"]: x["unit"] for x in MANIFEST["inputs"] if x["from"] == "measurements"} == presets.INPUT_UNITS
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert MANIFEST["validation"]["examples"]


def test_cli_printed_boundary_card_and_no_probability(tmp_path):
    proc = run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    data = outputs(tmp_path)
    assert data["threshold_score"]["value"] == -0.082
    assert data["prs_group"]["value"] == "at_or_above_threshold"
    text = (tmp_path / "out/report.md").read_text()
    assert text.index("论文卡片") < text.index("你的结果")
    assert "10.64898/2026.09.02.26362060" in text
    assert presets.BOUNDARY in text and "边界:" in text
    assert "预印本，未经同行评审" in text
    assert set(data) == {x["key"] for x in MANIFEST["outputs"]}
    assert not (tmp_path / "out/levers.json").exists()


@pytest.mark.parametrize("rows,extra", [
    ("PRS z-score,-0.082,%\n", []),
    ("PRS z-score,-0.082,\n", []),
    ("prs_z_score,100,score\n", []),
    ("prs_z_score,nan,score\n", []),
    ("prs_z_score,inf,score\n", []),
    ("", []),
    ("PRS percentile,80,%\n", []),
    ("prs_z_score,-0.082,score\n", ["--age", "64"]),
    ("prs_z_score,-0.082,score\n", ["--age", "bad"]),
    ("prs_z_score,-0.082,score\n", ["--sex", "bad"]),
    ("prs_z_score,-0.082,score\nprs_z_score,0.1,score\n", []),
])
def test_bad_inputs_exit_three(tmp_path, rows, extra):
    assert run(tmp_path, rows, extra=extra).returncode == 3
    assert (tmp_path / "out/problems.json").exists()
    assert all(x["value"] is None for x in outputs(tmp_path).values())
    text = (tmp_path / "out/report.md").read_text()
    assert "论文卡片" in text and presets.BOUNDARY in text
    assert "你的结果" not in text


@pytest.mark.parametrize("key,value", [
    ("ancestry", "EAS"), ("ancestry", "White"), ("model_id", "prs1"),
    ("gwas", "Jansen et al., 2019"), ("algorithm", "LDpred2 sparse"),
    ("hyperparameters", {"p": 0.000056, "h2": 0.07}),
    ("score_scale", "cohort_z_score"), ("matches_paper_processing", False),
    ("matches_paper_processing", "true"), ("source_note", ""),
])
def test_mismatched_or_unconfirmed_provenance_stops(tmp_path, key, value):
    meta = provenance()
    meta[key] = value
    assert run(tmp_path, metadata=meta).returncode == 3


def test_missing_provenance_field_and_bad_json(tmp_path):
    for key in provenance():
        meta = provenance()
        del meta[key]
        assert run(tmp_path, metadata=meta).returncode == 3
    assert run(tmp_path, metadata=[]).returncode == 3
    bad = tmp_path / "broken.json"
    bad.write_text("{")
    assert run(tmp_path, extra=["--provenance", str(bad)]).returncode == 3


def test_alias_and_stale_output_cleanup(tmp_path):
    assert run(tmp_path, "标准化多基因风险评分,-0.082,score\n").returncode == 0
    assert outputs(tmp_path)["threshold_score"]["value"] == -0.082
    assert run(tmp_path, "").returncode == 3
    assert all(x["value"] is None for x in outputs(tmp_path).values())
    assert run(tmp_path).returncode == 0
    assert not (tmp_path / "out/problems.json").exists()


def test_missing_arguments_are_structured(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(tmp_path / "out")], capture_output=True)
    assert proc.returncode == 3
    issues = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert {p["key"] for p in issues} >= {"prs_z_score", "age", "provenance"}
