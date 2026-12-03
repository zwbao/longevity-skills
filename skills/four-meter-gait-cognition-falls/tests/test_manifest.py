"""Printed constants first: Colcord et al. (2026), Methods and Table 2.

There is no printed individual 4MWT time -> group example. The times below
are synthetic software fixtures, not paper examples; validation stays draft.
Table 2 expected triples are printed demographic-adjusted IRR and 95% CI.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as pr
import presets
import skillkit

MANIFEST = json.loads((ROOT / "skill.json").read_text())


def test_printed_cutoffs_and_distance():
    # Methods, Gait speed: 4 m/time (s); below sex-specific median.
    assert presets.DISTANCE_M == 4
    assert presets.CUTOFFS == {"female": 0.56, "male": 0.69}


@pytest.mark.parametrize("sex,group,expected", [
    ("female", "slow_gait", (1.33, 1.03, 1.72)),
    ("female", "impaired_cognition", (1.06, 0.83, 1.36)),
    ("female", "both", (1.35, 1.06, 1.73)),
    ("male", "slow_gait", (1.70, 1.15, 2.50)),
    ("male", "impaired_cognition", (1.75, 1.21, 2.53)),
    ("male", "both", (2.34, 1.66, 3.30)),
    ("female", "none", (1.0, None, None)),
    ("male", "none", (1.0, None, None)),
])
def test_table_2_demographic_lookup(sex, group, expected):
    assert pr.cohort_association(sex, group) == expected


@pytest.mark.parametrize("sex,cutoff", [("female", 0.56), ("male", 0.69)])
def test_strict_cutoff_and_cognition(sex, cutoff):
    # Software edge cases, not printed clinical examples.
    assert pr.classify(cutoff, sex, "none") == "none"
    assert pr.classify(cutoff - 0.001, sex, "none") == "slow_gait"
    assert pr.classify(cutoff + 0.001, sex, "cind") == "impaired_cognition"
    for diagnosis in ("cind", "dementia"):
        assert pr.classify(cutoff, sex, diagnosis) == "impaired_cognition"
        assert pr.classify(cutoff - 0.001, sex, diagnosis) == "both"


def run_report(tmp_path, rows="4MWT,8,s\n", age="93.2", sex="male", cognition="cind", out=None):
    measurements = tmp_path / "measurements.csv"
    measurements.write_text("item,value,unit\n" + rows)
    out = out or tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(measurements), "--out", str(out)]
    for flag, value in (("--age", age), ("--sex", sex), ("--cognition", cognition)):
        if value is not None:
            args += [flag, value]
    result = subprocess.run(args, capture_output=True, text=True)
    return result, out


def test_report_result_and_paper_card(tmp_path):
    result, out = run_report(tmp_path)
    assert result.returncode == 0, result.stderr
    values = json.loads((out / "result.json").read_text())["outputs"]
    assert values["gait_cognition_group"]["value"] == "both"
    assert values["gait_cutoff_m_s"]["value"] == 0.69
    assert values["cohort_irr"]["value"] == 2.34
    assert values["cohort_irr_ci_low"]["value"] == 1.66
    assert values["cohort_irr_ci_high"]["value"] == 3.30
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的分组")
    assert presets.BOUNDARY in report and "边界:" in report
    assert "群体" in report and "仍在验证" in report
    assert "10.1007/s11357-026-02516-0" in report


def test_units_and_chinese_alias(tmp_path):
    first, out = run_report(tmp_path)
    baseline = json.loads((out / "result.json").read_text())
    second, out = run_report(tmp_path, rows="四米步行时间,8000,ms\n", sex="男", cognition="认知损害无痴呆")
    assert first.returncode == second.returncode == 0
    assert json.loads((out / "result.json").read_text()) == baseline


@pytest.mark.parametrize("kwargs,kind", [
    ({"rows": "4MWT,8,kg\n"}, "unit"),
    ({"rows": "4MWT,0,s\n"}, "range"),
    ({"rows": "4MWT,8000,s\n"}, "range"),
    ({"rows": ""}, "missing"),
    ({"rows": "4MWT,nan,s\n"}, "parse"),
    ({"rows": "4MWT,8,s\n4MWT,9,s\n"}, "duplicate"),
    ({"rows": "四米步行时间,8,\n"}, "unit_missing"),
    ({"age": None}, "missing"),
    ({"age": "89"}, "range"),
    ({"age": "nan"}, "value"),
    ({"sex": None}, "missing"),
    ({"sex": "unknown"}, "value"),
    ({"cognition": None}, "missing"),
    ({"cognition": "memory complaint"}, "value"),
])
def test_invalid_input_exits_3_without_result(tmp_path, kwargs, kind):
    # A successful old result must not survive a subsequent invalid run.
    success, out = run_report(tmp_path)
    assert success.returncode == 0
    result, out = run_report(tmp_path, **kwargs)
    assert result.returncode == 3, result.stderr
    assert not (out / "result.json").exists()
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert kind in {p["kind"] for p in problems}
    report = (out / "report.md").read_text()
    assert "这次没有计算" in report and "## 你的分组" not in report
    assert "## 论文卡片" in report and presets.BOUNDARY in report


def test_reference_group_does_not_mean_safe(tmp_path):
    result, out = run_report(tmp_path, rows="4MWT,4,s\n", sex="female", cognition="none")
    assert result.returncode == 0
    values = json.loads((out / "result.json").read_text())["outputs"]
    assert values["cohort_irr"]["value"] == 1.0
    assert values["cohort_irr_ci_low"]["value"] is None
    assert "参照组不等于没有跌倒风险" in (out / "report.md").read_text()


def test_manifest_contract():
    assert [s["key"] for s in MANIFEST["inputs"]] == ["walk_4m_time_s", "age", "sex", "cognition"]
    spec = skillkit.spec_by_key(MANIFEST, "walk_4m_time_s")
    assert spec["unit"] == "s" and spec["accept"] == {"ms": 0.001, "min": 60}
    assert spec["range"] == list(presets.TIME_RANGE_S)
    assert MANIFEST["population"]["age_years"] == [90.0, 103.3]
    assert MANIFEST["validation"]["status"] == "draft"
    assert {s["key"] for s in MANIFEST["outputs"]} == set(pr.calculate(8, "male", "cind"))
