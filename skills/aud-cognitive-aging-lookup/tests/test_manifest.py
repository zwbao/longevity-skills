"""Table 3 is the oracle; expected values are transcribed, never model-generated.

Baseline Age | Estimated cognitive aging equivalent to AUD [95% CI]
45 0.5 [-5.9, 6.9]; 50 2.7 [-3.2, 8.6]; 55 4.9 [-1.4, 11.2];
60 7.1 [-0.5, 14.7]; 65 9.3 [0.0, 18.7]; 70 11.5 [0.2, 22.9];
75 13.8 [0.2, 27.3]. Exact lookup, no rounding tolerance.
"""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def run(tmp_path, rows="lifetime_aud,1,1\n", age="60", include_file=True):
    path = tmp_path / "measurements.csv"
    path.write_text("item,value,unit\n" + rows, encoding="utf-8")
    out = tmp_path / "out"
    cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"), "--out", str(out)]
    if include_file:
        cmd += ["--measurements", str(path)]
    if age is not None:
        cmd += ["--age", age]
    return subprocess.run(cmd, capture_output=True, text=True), out


def outputs(out):
    return {k: v["value"] for k, v in json.loads((out / "result.json").read_text())["outputs"].items()}


@pytest.mark.parametrize("age,estimate,lower,upper", [
    (45, 0.5, -5.9, 6.9), (50, 2.7, -3.2, 8.6),
    (55, 4.9, -1.4, 11.2), (60, 7.1, -0.5, 14.7),
    (65, 9.3, 0.0, 18.7), (70, 11.5, 0.2, 22.9),
    (75, 13.8, 0.2, 27.3),
])
def test_printed_table_3(tmp_path, age, estimate, lower, upper):
    proc, out = run(tmp_path, age=str(age))
    assert proc.returncode == 0, proc.stderr
    result = outputs(out)
    assert result["match_status"] == "exact"
    for side in ("lower", "upper"):
        assert result[f"reference_age_{side}"] == age
        assert result[f"equivalent_years_at_{side}_age"] == estimate
        assert result[f"ci_lower_at_{side}_age"] == lower
        assert result[f"ci_upper_at_{side}_age"] == upper
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 查表结果")
    assert "预印本，未经同行评审" in report
    assert "人群估计的95%置信区间" in report
    from presets import BOUNDARY
    assert f"边界: {BOUNDARY}" in report


def test_between_nodes_shows_printed_neighbors_only(tmp_path):
    proc, out = run(tmp_path, age="62.5")
    assert proc.returncode == 0, proc.stderr
    r = outputs(out)
    assert r["match_status"] == "adjacent"
    assert (r["reference_age_lower"], r["reference_age_upper"]) == (60, 65)
    assert r["equivalent_years_at_lower_age"] == 7.1
    assert r["equivalent_years_at_upper_age"] == 9.3
    assert "没有该年龄的表值" in (out / "report.md").read_text()


def test_no_aud_is_not_zero_brain_aging(tmp_path):
    proc, out = run(tmp_path, "lifetime_aud,0,1\n")
    assert proc.returncode == 0, proc.stderr
    r = outputs(out)
    assert r["match_status"] == "no_lifetime_aud"
    assert all(v is None for k, v in r.items() if k not in ("age_years", "lifetime_aud", "match_status"))
    assert "不输出零岁" in (out / "report.md").read_text()


@pytest.mark.parametrize("rows,age", [
    ("lifetime_aud,1,mg/dL\n", "60"), ("lifetime_aud,2,1\n", "60"),
    ("lifetime_aud,-1,1\n", "60"), ("lifetime_aud,0.5,1\n", "60"),
    ("lifetime_aud,nan,1\n", "60"), ("lifetime_aud,unknown,1\n", "60"),
    ("", "60"), ("AUDIT-C,4,1\n", "60"),
    ("lifetime_aud,1,1\nlifetime_aud,0,1\n", "60"),
    ("lifetime_aud,1,1\n", None), ("lifetime_aud,1,1\n", "44.9"),
    ("lifetime_aud,1,1\n", "75.1"), ("lifetime_aud,1,1\n", "nan"),
    ("lifetime_aud,1,1\n", "inf"), ("lifetime_aud,1,1\n", "abc"),
])
def test_bad_input_exits_three(tmp_path, rows, age):
    proc, out = run(tmp_path, rows, age)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert all(v is None for v in outputs(out).values())
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report
    assert "## 查表结果" not in report
    from presets import BOUNDARY
    assert f"边界: {BOUNDARY}" in report


def test_manifest_and_presets():
    import presets
    m = json.loads((ROOT / "skill.json").read_text())
    specs = {i["key"]: i for i in m["inputs"]}
    assert specs["lifetime_aud"]["unit"] == presets.AUD_UNIT == "1"
    assert specs["lifetime_aud"]["range"] == list(presets.AUD_RANGE)
    assert specs["age"]["unit"] == presets.AGE_UNIT == "a"
    assert specs["age"]["range"] == list(presets.AGE_RANGE)
    assert m["validation"]["status"] == "draft"
    assert m["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert m["validation"]["examples"]
    assert "targets_flag" not in m["entry"]


def test_aliases_missing_file_and_stale_outputs(tmp_path):
    proc, out = run(tmp_path, "终生酒精使用障碍史,1,1\n")
    assert proc.returncode == 0, proc.stderr
    manifest = json.loads((ROOT / "skill.json").read_text())
    assert set(outputs(out)) == {s["key"] for s in manifest["outputs"]}
    proc, out = run(tmp_path, include_file=False)
    assert proc.returncode == 3
    assert all(v is None for v in outputs(out).values())
    proc, out = run(tmp_path)
    assert proc.returncode == 0
    assert not (out / "problems.json").exists()
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(tmp_path / "missing.csv"),
                           "--age", "60", "--out", str(out)], capture_output=True)
    assert proc.returncode == 3
    assert (out / "problems.json").exists()
