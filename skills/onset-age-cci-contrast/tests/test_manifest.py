"""Source transcription checks, then synthetic interface/algebra checks.

Written before implementation. Supplementary Table 2, pp. 26–32, prints
coefficients but no patient inputs with a predicted CCI contrast. These tests
do NOT establish reproduced validation. No calculated example is presented as
a printed paper result; the manifest must remain draft.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_printed_table2_coefficients():
    # Columns: Phecode, Coefficient-age:code, Coefficient-code.
    # Page 28: 401.1 | 0.00107182 | -0.0955089
    # Page 26: 250.2 | 0.00062657 | -0.0851737
    # Page 27: 289.4 | 0.00044615 | 0.05812349
    # Page 30: 512.2 | 0.00056099 | 0.03735339
    from presets import COEFFICIENTS
    for code, interaction, onset in [
        ("401.1", 0.00107182, -0.0955089),
        ("250.2", 0.00062657, -0.0851737),
        ("289.4", 0.00044615, 0.05812349),
        ("512.2", 0.00056099, 0.03735339),
    ]:
        assert COEFFICIENTS[code]["coefficient_age_onset"] == interaction
        assert COEFFICIENTS[code]["coefficient_onset"] == onset


def test_manifest_matches_presets_and_source():
    from presets import COEFFICIENTS, INPUT_SPECS
    manifest = json.loads((ROOT / "skill.json").read_text())
    for key, (unit, bounds) in INPUT_SPECS.items():
        spec = next(s for s in manifest["inputs"] if s["key"] == key)
        assert spec["unit"] == unit
        assert spec["range"] == list(bounds)
    rows = list(csv.DictReader((ROOT / "data/table2.tsv").open(), delimiter="\t"))
    assert set(COEFFICIENTS) == {r["phecode"] for r in rows}
    for row in rows:
        for key in ("coefficient_onset", "coefficient_age_onset"):
            assert COEFFICIENTS[row["phecode"]][key] == float(row[key])
    assert manifest["validation"]["status"] == "draft"
    assert manifest["inputs_status"] == "draft"


def run(tmp_path, text="marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n",
        age="60", code="401.1", sex=None):
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"), "--out", str(tmp_path / "out")]
    if text is not None:
        path = tmp_path / "history.csv"
        path.write_text(text)
        args += ["--measurements", str(path)]
    for flag, value in [("--age", age), ("--phecode", code), ("--sex", sex)]:
        if value is not None:
            args += [flag, value]
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, tmp_path / "out"


def test_normal_cli_matches_printed_equation(tmp_path):
    # Synthetic interface fixture, NOT a paper-printed worked example.
    # Independent expansion of the printed interaction model with Table 2
    # constants; no asserted numeric prediction manufactured by our script.
    proc, out = run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    got = json.loads((out / "result.json").read_text())["outputs"]
    expected = (-0.0955089 * 40 + 0.00107182 * 60 * 40) - (
        -0.0955089 * 50 + 0.00107182 * 60 * 50)
    assert got["cci_contrast"]["value"] == pytest.approx(expected)
    assert got["phecode"]["value"] == "401.1"
    report = (out / "report.md").read_text()
    assert report.index("论文卡片") < report.index("你的模型对照")
    assert "年龄校正 CCI" in report and "边界:" in report
    assert "不能据此开始或停止任何药物" in report
    assert "尚未复现论文印出的个人示例" in report
    assert "result" not in report


def test_difference_algebra_all_rows():
    from personal_report import contrast
    from presets import COEFFICIENTS
    # Identities exercise every row without inventing reference predictions.
    for code in COEFFICIENTS:
        assert contrast(code, 60, 40, 50) == -contrast(code, 60, 50, 40)
        assert contrast(code, 60, 40, 40) == 0
        assert contrast(code, 60, 40, 50) == pytest.approx(
            contrast(code, 60, 40, 45) + contrast(code, 60, 45, 50))


@pytest.mark.parametrize("text,age,code", [
    (None, "60", "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,40,mg/L\nreference_onset_age_years,50,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,150,a\nreference_onset_age_years,50,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,61,a\nreference_onset_age_years,50,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,61,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,0,a\nreference_onset_age_years,50,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,NaN,a\nreference_onset_age_years,50,a\n", "60", "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n", None, "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n", "abc", "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n", "inf", "401.1"),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n", "60", None),
    ("marker,value,unit\nonset_age_years,40,a\nreference_onset_age_years,50,a\n", "60", "I10"),
])
def test_invalid_input_exit3_no_result(tmp_path, text, age, code):
    proc, out = run(tmp_path, text, age, code)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "论文卡片" in report and "这次没有计算" in report
    assert "预测差值：" not in report


def test_month_conversion_and_sex_cancellation(tmp_path):
    _, out = run(tmp_path, sex="female")
    baseline = json.loads((out / "result.json").read_text())["outputs"]
    proc, out = run(tmp_path, "marker,value,unit\n首次诊断年龄,480,mo\n参照首次诊断年龄,600,mo\n", sex="male")
    assert proc.returncode == 0, proc.stderr
    assert json.loads((out / "result.json").read_text())["outputs"] == baseline


def test_bad_rerun_clears_stale_output(tmp_path):
    proc, out = run(tmp_path)
    assert proc.returncode == 0
    proc, out = run(tmp_path, age="bad")
    assert proc.returncode == 3
    assert not (out / "result.json").exists()


def test_missing_file_exit3(tmp_path):
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(tmp_path / "absent.csv"), "--out", str(tmp_path / "out")],
                          capture_output=True, text=True)
    assert proc.returncode == 3, proc.stderr
