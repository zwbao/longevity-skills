"""Table 3 per-term HRs are the external numerical oracle.

These are unit contrasts, not published patient profiles. The paper prints
coefficients and exp(coefficient) HRs, but no complete patient prediction.
The command-line fixtures are synthetic transport fixtures only.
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


def test_table3_per_term_hazard_ratios():
    # Verbatim Table 3 cells: Model Term | Coefficient | HR (95% CI)
    # cg10752406 | -5.853 | 0.003 (0.0000831, 0.099)
    # Age, years | 0.054 | 1.056 (1.034, 1.077)
    # Male | 0.020 | 1.020 (0.752, 1.383)
    # APOE ε4, allele count | 0.686 | 1.986 (1.596, 2.472)
    # MMSE | -0.213 | 0.808 (0.742, 0.881)
    # Education, years | -0.014 | 0.986 (0.932, 1.044)
    printed = [
        ("cg10752406_beta", -5.853, 0.003),
        ("age_years", 0.054, 1.056),
        ("male_indicator", 0.020, 1.020),
        ("apoe4_count", 0.686, 1.986),
        ("mmse_score", -0.213, 0.808),
        ("education_years", -0.014, 0.986),
    ]
    zero_contrast = dict.fromkeys(presets.COEFFICIENTS, 0.0)
    for key, coefficient, expected in printed:
        assert presets.COEFFICIENTS[key] == coefficient
        # Both printed coefficients and HRs are rounded to 3 decimal places.
        tolerance = 0.0005 + math.exp(coefficient) * math.expm1(0.0005)
        contrast = dict(zero_contrast, **{key: 1.0})
        assert report.relative_hazard(contrast, zero_contrast) == pytest.approx(
            expected, abs=tolerance, rel=0
        )


def test_manifest_matches_presets():
    specs = {s["key"]: s for s in MANIFEST["inputs"]}
    for key, unit in presets.UNITS.items():
        assert specs[key]["unit"] == unit
        assert specs[key]["required"]
    assert set(presets.COEFFICIENTS) == set(presets.UNITS)
    assert specs["cg10752406_beta"]["accept"] == {"%": 0.01}
    assert specs["cg10752406_beta"]["unit_required"]
    assert MANIFEST["entry"]["levers_json"]


def write_csv(path, values):
    path.write_text("marker,value,unit\n" + "".join(
        f"{k},{v},{presets.UNITS[k]}\n" for k, v in values.items()
    ))
    return path


@pytest.fixture
def files(tmp_path):
    # Synthetic harness: only age differs by the Table 3 one-year contrast.
    reference = dict(cg10752406_beta=0.5, age_years=73.54,
                     male_indicator=0, apoe4_count=1, mmse_score=28,
                     education_years=16.24)
    current = {k: v for k, v in reference.items()
               if k not in ("age_years", "male_indicator")}
    m = write_csv(tmp_path / "m.csv", current)
    r = write_csv(tmp_path / "r.csv", reference)
    out = tmp_path / "out"
    argv = ["--measurements", str(m), "--reference", str(r),
            "--age", "74.54", "--sex", "female", "--stage", "cu",
            "--out", str(out)]
    return m, r, out, argv


def test_cli_result_reproduces_table3_age_contrast(files):
    _, _, out, argv = files
    run = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                          *argv], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    result = json.loads((out / "result.json").read_text())
    assert result["outputs"]["relative_hazard"]["value"] == pytest.approx(1.056, abs=0.0011)
    text = (out / "report.md").read_text()
    assert text.index("## 论文卡片") < text.index("## 你的模型对照")
    assert "绝对发病概率" in text and f"边界: {presets.BOUNDARY}" in text
    levers = json.loads((out / "levers.json").read_text())
    assert {s["key"] for s in levers["sensitivity"]} == set(presets.COEFFICIENTS)


@pytest.mark.parametrize("replacement", [
    "cg10752406_beta,0.5,mg/L",  # wrong unit
    "cg10752406_beta,1.1,1",   # outside beta range
    "cg10752406_beta,nan,1",
    "cg10752406,0.5,",         # ambiguous beta/% alias without units
    "",                       # missing methylation
    "unknown_marker,0.5,1",
])
def test_invalid_measurement_exits_three_without_result(files, replacement):
    m, _, out, argv = files
    assert report.main(argv) == 0  # stale success must not survive a failure
    m.write_text(m.read_text().replace("cg10752406_beta,0.5,1", replacement))
    assert report.main(argv) == 3
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "levers.json").exists()
    assert all(x["value"] is None for x in json.loads(
        (out / "result.json").read_text())["outputs"].values())
    text = (out / "report.md").read_text()
    assert "## 论文卡片" in text and "## 你的模型对照" not in text


def test_percent_conversion_and_targets_use_printed_mmse_hr(files, tmp_path):
    m, _, out, argv = files
    m.write_text(m.read_text().replace("cg10752406_beta,0.5,1", "cg10752406,50,%"))
    target = write_csv(tmp_path / "targets.csv", {"mmse_score": 29})
    assert report.main(argv + ["--targets", str(target)]) == 0
    levers = json.loads((out / "levers.json").read_text())
    assert levers["targets"]["hazard_ratio_vs_current"] == pytest.approx(0.808, abs=0.001)
    assert levers["levers"][0]["hazard_ratio_vs_current"] == pytest.approx(0.808, abs=0.001)


@pytest.mark.parametrize("key,value", [("apoe4_count", 0.5), ("male_indicator", 0.5)])
def test_reference_discrete_codes_are_checked(files, key, value):
    _, r, out, argv = files
    text = r.read_text()
    old = "1" if key == "apoe4_count" else "0"
    r.write_text(text.replace(f"{key},{old},1", f"{key},{value},1"))
    assert report.main(argv) == 3
    assert "reference" in (out / "problems.json").read_text()


@pytest.mark.parametrize("flag,value", [("--age", "nan"), ("--age", "abc"),
                                        ("--age", "150"), ("--sex", "unknown"),
                                        ("--stage", "ad")])
def test_invalid_profile_exits_three(files, flag, value):
    _, _, _, argv = files
    argv[argv.index(flag) + 1] = value
    assert report.main(argv) == 3


def test_missing_reference_is_not_replaced_by_population_mean(files):
    _, _, _, argv = files
    i = argv.index("--reference")
    del argv[i:i + 2]
    assert report.main(argv) == 3


def test_invalid_target_stops_all_outputs(files, tmp_path):
    _, _, out, argv = files
    target = tmp_path / "bad.csv"
    target.write_text("marker,value,unit\nMMSE,31,score\n")
    assert report.main(argv + ["--targets", str(target)]) == 3
    assert not (out / "levers.json").exists()
