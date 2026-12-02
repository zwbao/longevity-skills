"""Paper examples first: Ward et al., medRxiv 2026, Discussion and Table 3.

The two printed controls are explicitly described as having extreme PRS;
these tests reproduce threshold membership, never a diagnosis or probability.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from presets import MODELS, BOUNDARY, PRS_KEY, PRS_UNIT

MANIFEST = json.loads((ROOT / "skill.json").read_text())


def run_report(tmp_path, score="0.561", ancestry="AMR", unit="1", extra=None,
               model=None, standardization="paper-reference", age="90"):
    measurements = tmp_path / "measurements.csv"
    measurements.write_text(f"item,value,unit\n{PRS_KEY},{score},{unit}\n")
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(measurements), "--ancestry", ancestry,
            "--model", model or MODELS.get(ancestry, MODELS["AMR"])["id"],
            "--standardization", standardization, "--age", age, "--out", str(out)]
    args += extra or []
    proc = subprocess.run(args, capture_output=True, text=True)
    result = json.loads((out / "result.json").read_text())["outputs"]
    report = (out / "report.md").read_text()
    return proc, result, report, out


def test_printed_amr_control(tmp_path):
    # Discussion: AMR control with extreme PRS; observed 0.561, threshold 0.543.
    proc, result, report, _ = run_report(tmp_path, score="0.561", age="90")
    assert proc.returncode == 0, proc.stderr
    assert result["prs_z"]["value"] == 0.561
    assert result["threshold_z"]["value"] == 0.543
    assert result["threshold_membership"]["value"] == "at_or_above"
    assert BOUNDARY in report
    assert report.startswith("# 祖源特定极端 PRS 阈值对照\n\n## 论文卡片")
    assert "个人患病概率" in report and "预印本，未经同行评审" in report


def test_printed_eas_control(tmp_path):
    # Discussion: EAS control with extreme PRS; observed 0.466, threshold 0.398.
    proc, result, _, _ = run_report(tmp_path, score="0.466", ancestry="EAS", age="72")
    assert proc.returncode == 0, proc.stderr
    assert result["prs_z"]["value"] == 0.466
    assert result["threshold_z"]["value"] == 0.398
    assert result["threshold_membership"]["value"] == "at_or_above"


@pytest.mark.parametrize("ancestry,cutoff", [("AMR", 0.543), ("AFR", 0.485),
                                           ("EAS", 0.398), ("EUR", 0.619)])
def test_table3_threshold_and_inclusive_operator(tmp_path, ancestry, cutoff):
    # Table 3 cutoffs; findOptimalThreshold.py and Figure 2 use >=.
    proc, result, _, _ = run_report(tmp_path, str(cutoff), ancestry)
    assert proc.returncode == 0
    assert result["threshold_z"]["value"] == cutoff
    assert result["threshold_membership"]["value"] == "at_or_above"
    proc, result, report, _ = run_report(tmp_path, str(cutoff - 0.001), ancestry)
    assert proc.returncode == 0
    assert result["threshold_membership"]["value"] == "below"
    assert "不能解释为低风险" in report


@pytest.mark.parametrize("kwargs,kind", [
    ({"unit": "%"}, "unit"), ({"score": "99"}, "range"),
    ({"score": ""}, "missing"), ({"score": "nan"}, "parse"),
    ({"age": "64"}, "range"), ({"age": "unknown"}, "parse"),
    ({"ancestry": "CSA"}, "category"), ({"model": "generic_AD_PRS"}, "model"),
    ({"standardization": "cohort-z"}, "standardization"),
    ({"extra": ["--measurements", "/nonexistent/prs.csv"]}, "file"),
])
def test_invalid_inputs_clear_stale_results(tmp_path, kwargs, kind):
    # Deliberately reuse a successful output directory: stale results must disappear.
    assert run_report(tmp_path)[0].returncode == 0
    proc, result, report, out = run_report(tmp_path, **kwargs)
    assert proc.returncode == 3, proc.stderr
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert kind in [p["kind"] for p in problems]
    assert all(v["value"] is None for v in result.values())
    assert "这次没有计算" in report and BOUNDARY in report
    assert "## 论文卡片" in report
    assert run_report(tmp_path)[0].returncode == 0
    assert not (out / "problems.json").exists()


def test_missing_all_inputs(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(out)], capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
    assert (out / "problems.json").exists()


def test_manifest_contract():
    specs = {x["key"]: x for x in MANIFEST["inputs"]}
    assert specs[PRS_KEY]["unit"] == PRS_UNIT == "1"
    assert specs[PRS_KEY]["range"] == [-10, 10]
    assert specs["age"]["unit"] == "a"
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert len(MANIFEST["validation"]["examples"]) == 2
    assert MANIFEST["inputs_status"] == "verified"
    assert set(x["key"] for x in MANIFEST["outputs"]) == {
        "prs_z", "threshold_z", "threshold_membership"}
    assert "targets_flag" not in MANIFEST["entry"]
