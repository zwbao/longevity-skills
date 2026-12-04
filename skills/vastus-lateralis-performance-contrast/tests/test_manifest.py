"""Written before implementation; expected values are printed by Phillip 2026.

Discussion / Principal findings and interpretation:
"In men, the effect was smaller (0.011 m/s per 1 mm) and not statistically significant."
This independently checks the sum of the two terms in Supplementary Table 3.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


def test_printed_male_one_mm_contrast():
    # Input is the printed 1-mm contrast, not invented absolute thicknesses.
    # Code must use S3's main effect and interaction, not hardcode this output.
    assert report.contrast(1, "male")["gait_speed_difference_m_s"] == pytest.approx(0.011, abs=0.0005)


def test_printed_unit_contrasts():
    # Table 3 and Table 4, US-MT (per 1 mm increase).
    actual = report.contrast(1, "female")
    assert actual["gait_speed_difference_m_s"] == pytest.approx(0.037)
    assert actual["gait_speed_ci_low_m_s"] == pytest.approx(0.022)
    assert actual["gait_speed_ci_high_m_s"] == pytest.approx(0.051)
    assert actual["sts_count_ratio"] == pytest.approx(1.24)
    assert actual["sts_ratio_ci_low"] == pytest.approx(1.00)
    assert actual["sts_ratio_ci_high"] == pytest.approx(1.53)


def test_manifest_matches_presets():
    m = json.loads((ROOT / "skill.json").read_text())
    specs = {s["key"]: s for s in m["inputs"]}
    for key, unit in presets.INPUT_UNITS.items():
        assert specs[key]["unit"] == unit
    for key in presets.THICKNESS_KEYS:
        assert specs[key]["range"] == list(presets.THICKNESS_RANGE)
        assert specs[key]["accept"]["cm"] == 10
        assert specs[key]["unit_required"]
    assert specs["age"]["range"] == list(presets.AGE_RANGE)


ROWS = "股外侧肌厚度,16,mm\n参照股外侧肌厚度,15,mm\n"


def run_cli(tmp_path, rows=ROWS, targets=None, extra=()):
    p = tmp_path / "measurements.csv"
    p.write_text("marker,value,unit\n" + rows)
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
            "--measurements", str(p), "--age", "84", "--sex", "male",
            "--eligible", "1", "--out", str(tmp_path / "out")]
    if targets is not None:
        t = tmp_path / "targets.csv"
        t.write_text("marker,value,unit\n" + targets)
        args += ["--targets", str(t)]
    return subprocess.run(args + list(extra), capture_output=True, text=True)


def test_result_units_and_targets(tmp_path):
    # 16 and 15 are test fixtures only; their difference is the printed 1 mm.
    done = run_cli(tmp_path, ROWS.replace(",16,mm", ",1.6,cm"),
                   targets="vl_thickness_mm,16,mm\n")
    assert done.returncode == 0, done.stderr
    out = tmp_path / "out"
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["gait_speed_difference_m_s"]["value"] == pytest.approx(0.011, abs=0.0005)
    assert result["sts_count_ratio"]["value"] == pytest.approx(1.24)
    assert result["gait_speed_ci_low_m_s"]["value"] is None
    levers = json.loads((out / "levers.json").read_text())
    assert levers["schema"] == "longevity-levers/1"
    assert len(levers["sensitivity"]) == 2
    assert len(levers["levers"]) == 1
    assert levers["targets"]["outputs"]["sts_count_ratio"] == pytest.approx(1.24)
    text = (out / "report.md").read_text()
    assert text.index("## 论文卡片") < text.index("## 同条件比较")
    assert "边界：" in text and presets.BOUNDARY in text
    assert "未达到统计学显著" in text


@pytest.mark.parametrize("rows,targets,extra", [
    (ROWS.replace("mm", "kg"), None, ()),
    (ROWS.replace(",16,", ",61,"), None, ()),
    (ROWS.splitlines()[0] + "\n", None, ()),
    (ROWS.replace(",16,", ",nan,"), None, ()),
    (ROWS.replace(",mm", ","), None, ()),
    (ROWS, "vl_thickness_mm,2,kg\n", ()),
    (ROWS, "vl_thickness_mm,61,mm\n", ()),
    (ROWS, "reference_vl_thickness_mm,15,mm\n", ()),
    (ROWS, "unknown,16,mm\n", ()),
    (ROWS, "", ()),
    (ROWS, None, ("--age", "64")),
    (ROWS, None, ("--age", "abc")),
    (ROWS, None, ("--sex", "unknown")),
    (ROWS, None, ("--eligible", "0")),
    (ROWS, None, ("--eligible", "0.5")),
])
def test_input_problems_exit_three(tmp_path, rows, targets, extra):
    assert run_cli(tmp_path).returncode == 0
    done = run_cli(tmp_path, rows, targets, extra)
    assert done.returncode == 3, done.stderr
    out = tmp_path / "out"
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    assert not (out / "levers.json").exists()
    text = (out / "report.md").read_text()
    assert "论文卡片" in text and "这次没有计算" in text
    assert "## 同条件比较" not in text


def test_reverse_contrast_and_male_ci():
    positive = report.contrast(1, "female")
    negative = report.contrast(-1, "female")
    assert negative["gait_speed_ci_low_m_s"] == -positive["gait_speed_ci_high_m_s"]
    assert negative["sts_ratio_ci_low"] == pytest.approx(1 / positive["sts_ratio_ci_high"])
    assert negative["sts_ratio_ci_high"] == pytest.approx(1 / positive["sts_ratio_ci_low"])
    assert report.contrast(1, "male")["gait_speed_ci_high_m_s"] is None


def test_target_replaces_personal_thickness_with_reference_fixed(tmp_path):
    # Current is the reference (identity); target is the paper's 1-mm contrast.
    done = run_cli(tmp_path, ROWS.replace(",16,", ",15,"),
                   targets="vl_thickness_mm,16,mm\n")
    assert done.returncode == 0, done.stderr
    levers = json.loads((tmp_path / "out/levers.json").read_text())
    assert levers["current"]["sts_count_ratio"] == 1
    assert levers["current"]["gait_speed_difference_m_s"] == 0
    assert levers["targets"]["outputs"]["gait_speed_difference_m_s"] == pytest.approx(0.011, abs=0.0005)
    assert levers["targets"]["outputs"]["sts_count_ratio"] == pytest.approx(1.24)
    assert levers["levers"][0]["change"]["gait_speed_difference_m_s"] == pytest.approx(0.011, abs=0.0005)
    assert levers["levers"][0]["change"]["sts_count_ratio"] == pytest.approx(1.24 - 1)


def test_missing_required_inputs_produce_actionable_problems(tmp_path):
    done = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--out", str(tmp_path / "out")], capture_output=True, text=True)
    assert done.returncode == 3, done.stderr
    problems = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert {p["key"] for p in problems} == {
        "vl_thickness_mm", "reference_vl_thickness_mm", "age", "sex", "eligible"}
