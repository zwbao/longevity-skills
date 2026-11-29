"""Contract tests only: the paper prints no paired input/output ratio example.

Synthetic signals below are not study participants or paper validation values.
Success checks use inverse arithmetic identities, not invented paper outputs.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets


def run(tmp_path, changes=None, omit=(), specimen="postmortem-dlpfc",
        normalization="tissue-weight-and-internal-standard", aliases=False):
    signals = {"aa": 80, "epa": 4, "dha": 120, "dpa": 0.4,
               "txb2": 0.12, "ltb4": 0.06, "lxa4": 0.008}
    rows = {f"{k}_normalized_score": [v, "score"] for k, v in signals.items()}
    rows.update(changes or {})
    source = tmp_path / "lipids.csv"
    with source.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["marker", "value", "unit"])
        for key, (value, unit) in rows.items():
            if key not in omit:
                writer.writerow([key.split("_")[0].upper() if aliases else key, value, unit])
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--lipids", str(source), "--out", str(out)]
    if specimen is not None:
        args += ["--specimen", specimen]
    if normalization is not None:
        args += ["--normalization", normalization]
    return subprocess.run(args, text=True, capture_output=True), out, rows


def test_manifest_matches_presets_and_draft_status():
    m = json.loads((ROOT / "skill.json").read_text())
    specs = [s for s in m["inputs"] if s["from"] == "measurements"]
    assert [s["key"] for s in specs] == list(presets.INPUT_KEYS)
    assert all(s["unit"] == presets.INPUT_UNIT for s in specs)
    assert all(s["range"] == list(presets.INPUT_RANGE) for s in specs)
    assert [s["key"] for s in m["outputs"]] == [k for k, _ in presets.RATIOS]
    assert all(s["unit"] == "1" for s in m["outputs"])
    assert m["validation"]["status"] == m["inputs_status"] == "draft"
    assert "targets_flag" not in m["entry"]


@pytest.mark.parametrize("aliases", [False, True])
def test_result_satisfies_ratio_identity_and_report_contract(tmp_path, aliases):
    proc, out, rows = run(tmp_path, aliases=aliases)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert set(result) == {key for key, _ in presets.RATIOS}
    for output, numerator in presets.RATIOS:
        assert result[output]["unit"] == "1"
        assert result[output]["value"] * rows[presets.DENOMINATOR][0] == pytest.approx(rows[numerator][0])
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 样本比值")
    assert "10.1016/j.ebiom.2026.106421" in report
    assert presets.BOUNDARY in report and "draft" in report
    assert not (out / "problems.json").exists()
    assert not (out / "levers.json").exists()


@pytest.mark.parametrize("changes,omit,specimen,normalization", [
    ({"epa_normalized_score": [4, "mg/L"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"epa_normalized_score": [4, ""]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"aa_normalized_score": [0, "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"epa_normalized_score": [-1, "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"epa_normalized_score": [1e13, "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"epa_normalized_score": ["NaN", "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"epa_normalized_score": ["<LOD", "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({}, ("lxa4_normalized_score",), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({}, (), "plasma", "tissue-weight-and-internal-standard"),
    ({}, (), None, "tissue-weight-and-internal-standard"),
    ({}, (), "postmortem-dlpfc", "tissue-weight-only"),
    ({}, (), "postmortem-dlpfc", None),
    ({"unknown_lipid": [4, "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
    ({"aa_normalized_score": [1e-320, "score"]}, (), "postmortem-dlpfc", "tissue-weight-and-internal-standard"),
])
def test_invalid_inputs_exit_three_and_clear_previous_result(tmp_path, changes, omit, specimen, normalization):
    proc, out, _ = run(tmp_path)
    assert proc.returncode == 0
    proc, out, _ = run(tmp_path, changes, omit, specimen, normalization)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and presets.BOUNDARY in report
    assert "## 样本比值" not in report


@pytest.mark.parametrize("missing_file", [False, True])
def test_absent_measurements_exit_three(tmp_path, missing_file):
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"), "--out", str(out)]
    if missing_file:
        args += ["--lipids", str(tmp_path / "absent.csv")]
    proc = subprocess.run(args, capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
