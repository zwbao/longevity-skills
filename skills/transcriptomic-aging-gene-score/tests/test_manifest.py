"""Contract tests, NOT a reproduction of a printed personal TAGS example.

No input/output example was published. The normal-path check independently
evaluates Eq. (1) using published base_mean values as a software fixture;
these means are not a person's measurements or a published predicted score.
"""
import csv
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets
import skillkit

MANIFEST = json.loads((ROOT / "skill.json").read_text())


def source(clock="Horvath"):
    with (ROOT / "data" / f"Significant_DEG_{clock}_fdr01.csv").open() as f:
        return list(csv.DictReader(f))


def fixture(path, rows=None):
    rows = rows if rows is not None else [
        (r["geneID"], r["base_mean"], "1") for r in source()
    ]
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["marker", "value", "unit"])
        writer.writerows(rows)
    return path


def run(tmp_path, rows=None, extra=()):
    measurements = fixture(tmp_path / "input.csv", rows)
    return report.main([
        "--measurements", str(measurements), "--clock", "Horvath",
        "--normalization", presets.NORMALIZATION,
        "--out", str(tmp_path / "out"), *extra,
    ])


def test_published_weight_and_gene_count_audit():
    # Published author CSV, first Horvath record; this is a coefficient check,
    # not a personal-output validation example.
    first = source()[0]
    assert first["geneID"] == "ENSG00000081189"
    assert float(first["coeff_log2"]) == -0.007699341
    # Results/Fig 2b counts named genes, whereas Eq1 uses all published ENSG rows.
    counts = {"Horvath": 49, "Hannum": 142, "PhenoAge": 455,
              "GrimAge": 676, "DunedinPACE": 3204}
    for clock, printed_count in counts.items():
        assert len({r["gene_symbol"] for r in source(clock) if r["gene_symbol"]}) == printed_count
        assert len(source(clock)) == presets.GENE_COUNTS[clock]
    for entry in MANIFEST["data_files"]:
        assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_manifest_keys_units_and_complete_weights():
    models = presets.load_weights()
    declared = {s["key"]: s for s in MANIFEST["inputs"] if s["from"] == "measurements"}
    assert set(declared) == {k for weights in models.values() for k in weights}
    assert all(s["unit"] == presets.UNIT and s["range"] == list(presets.EXPRESSION_RANGE)
               for s in declared.values())
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["inputs_status"] == "draft"
    assert len(skillkit.alias_index(list(declared.values()))) >= len(declared)


@pytest.mark.parametrize("clock", presets.CLOCKS)
def test_normal_result_against_decimal_equation(tmp_path, clock):
    rows = source(clock)
    measurement = fixture(tmp_path / "input.csv", [(r["geneID2"], r["base_mean"], "1") for r in rows])
    code = report.main(["--measurements", str(measurement), "--clock", clock,
                        "--normalization", presets.NORMALIZATION, "--out", str(tmp_path / "out")])
    assert code == 0
    # Independent arithmetic check only; no hardcoded, invented reference score.
    expected = sum(Decimal(r["coeff_log2"]) * Decimal(r["base_mean"]) for r in rows) / Decimal(len(rows))
    result = json.loads((tmp_path / "out/result.json").read_text())
    assert result["outputs"][presets.output_key(clock)]["value"] == pytest.approx(float(expected), abs=1e-12)
    text = (tmp_path / "out/report.md").read_text()
    assert text.startswith("## 论文卡片")
    assert "10.1038/s41514-026-00446-x" in text
    assert "仍在验证" in text and "边界：" in text
    assert presets.BOUNDARY in text


@pytest.mark.parametrize("bad_value,bad_unit", [("1", "CPM"), ("31", "1"), ("nan", "1"), ("1", "")])
def test_bad_measurement_stops_and_clears_old_result(tmp_path, bad_value, bad_unit):
    assert run(tmp_path) == 0
    rows = [(r["geneID"], r["base_mean"], "1") for r in source()]
    rows[0] = (rows[0][0], bad_value, bad_unit)
    assert run(tmp_path, rows) == 3
    assert (tmp_path / "out/problems.json").exists()
    assert not (tmp_path / "out/result.json").exists()
    assert not (tmp_path / "out/levers.json").exists()
    text = (tmp_path / "out/report.md").read_text()
    assert text.startswith("## 论文卡片") and "没有计算 TAGS" in text


def test_missing_gene_is_not_imputed_or_dropped(tmp_path):
    rows = [(r["geneID"], r["base_mean"], "1") for r in source()[1:]]
    assert run(tmp_path, rows) == 3
    problems = json.loads((tmp_path / "out/problems.json").read_text())["problems"]
    assert any(p["key"] == "ENSG00000081189_log2cpm" and p["kind"] == "missing" for p in problems)


def test_scale_confirmation_and_file_errors(tmp_path):
    for extra in (["--normalization", "TPM"], ["--measurements", str(tmp_path / "absent.csv")],
                  ["--clock", "unknown"], ["--age", "not-a-number"]):
        assert run(tmp_path, extra=extra) == 3


def test_duplicate_gene_conflict(tmp_path):
    rows = [(r["geneID"], r["base_mean"], "1") for r in source()]
    rows.append((source()[0]["geneID2"], "1", "1"))
    assert run(tmp_path, rows) == 3


def test_targets_sensitivity_uses_published_coefficient(tmp_path):
    target = fixture(tmp_path / "targets.csv", [("ENSG00000081189", "1", "1")])
    assert run(tmp_path, extra=["--targets", str(target)]) == 0
    levers = json.loads((tmp_path / "out/levers.json").read_text())
    key = "ENSG00000081189_log2cpm"
    slope = next(s for s in levers["sensitivity"] if s["key"] == key)
    output = presets.output_key("Horvath")
    assert slope["score_per_unit"][output] * presets.GENE_COUNTS["Horvath"] == pytest.approx(-0.007699341)
    lever = levers["levers"][0]
    assert lever["delta"][output] == pytest.approx(slope["score_per_unit"][output] * (lever["to"] - lever["from"]))
    assert levers["targets"][output] == pytest.approx(levers["current"][output] + lever["delta"][output])
    target.write_text("marker,value,unit\nunknown_gene,1,1\n")
    assert run(tmp_path, extra=["--targets", str(target)]) == 3


def test_default_all_uses_one_shared_expression_vector(tmp_path):
    # Shared genes must have the same personal expression across all five scores;
    # this fixture uses the first published mean encountered for each ENSG.
    expressions = {}
    for clock in presets.CLOCKS:
        for row in source(clock):
            expressions.setdefault(row["geneID"], row["base_mean"])
    path = fixture(tmp_path / "all.csv", [(g, v, "1") for g, v in expressions.items()])
    out = tmp_path / "out"
    args = ["--measurements", str(path), "--normalization", presets.NORMALIZATION, "--out", str(out)]
    assert report.main(args) == 0
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert set(result) == {presets.output_key(c) for c in presets.CLOCKS}
    for clock in presets.CLOCKS:
        rows = source(clock)
        expected = sum(Decimal(r["coeff_log2"]) * Decimal(expressions[r["geneID"]]) for r in rows) / Decimal(len(rows))
        assert result[presets.output_key(clock)]["value"] == pytest.approx(float(expected), abs=1e-12)
    # Failure in one selected panel invalidates the entire all-model run.
    expressions.pop(source("DunedinPACE")[-1]["geneID"])
    fixture(path, [(g, v, "1") for g, v in expressions.items()])
    assert report.main(args) == 3
    assert not (out / "result.json").exists()
