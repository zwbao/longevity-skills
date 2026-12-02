"""Engineering checks, NOT reproduction of a printed patient example.

Supplementary Table 6 (p. 9) prints the 17 allele pairs below. Supplementary
Figure 2 (p. 18) prints totals, but no corresponding individual genotypes.
Synthetic input vectors test the sum rule only; validation must remain draft.
"""

import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Independent transcription of Supplementary Table 6, rsID / Risk allele /
# Non-effect allele. These are published lookup entries, not patient inputs.
PRINTED_PAIRS = [
    ("rs11191865", "A", "G"), ("rs12610495", "G", "A"),
    ("rs1278769", "G", "A"), ("rs1981997", "G", "A"),
    ("rs2034650", "A", "G"), ("rs2076295", "G", "T"),
    ("rs2609255", "G", "T"), ("rs2736100", "A", "C"),
    ("rs35705950", "T", "G"), ("rs4387287", "A", "C"),
    ("rs4727443", "C", "A"), ("rs5743890", "T", "C"),
    ("rs5743894", "C", "T"), ("rs6793295", "C", "T"),
    ("rs7725218", "G", "A"), ("rs7934606", "C", "T"),
    ("rs3893252", "T", "C"),
]


def manifest():
    return json.loads((ROOT / "skill.json").read_text())


def rows():
    # Deliberately synthetic, never labelled as one of the 48 study patients.
    return [(f"{rs}_{ea.lower()}_count", str(i % 3), "1")
            for i, (rs, ea, _) in enumerate(PRINTED_PAIRS)]


def run(tmp_path, data=None, extra=()):
    path = tmp_path / "counts.csv"
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["marker", "value", "unit"])
        writer.writerows(rows() if data is None else data)
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                           "--measurements", str(path), "--out", str(out), *extra],
                          capture_output=True, text=True)
    return proc, out


def test_supplement_table6_lookup_and_manifest():
    sys.path.insert(0, str(ROOT / "scripts"))
    import presets

    assert presets.ALLELES == PRINTED_PAIRS
    assert len(presets.ALLELES) == 17  # Printed n=17, not score validation.
    specs = [s for s in manifest()["inputs"] if s["from"] == "measurements"]
    assert {s["key"]: (s["unit"], tuple(s["range"])) for s in specs} == presets.INPUTS
    assert all(s["required"] and not s.get("accept") for s in specs)
    assert manifest()["validation"]["status"] == "draft"
    assert manifest()["inputs_status"] == "draft"
    assert "targets_flag" not in manifest()["entry"]


def test_synthetic_sum_and_paper_card(tmp_path):
    proc, out = run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())
    # Independent arithmetic oracle from the supplied inputs, not a number
    # obtained by running the implementation or claimed to occur in the paper.
    assert result["outputs"]["effect_allele_count"]["value"] == sum(int(r[1]) for r in rows())
    assert set(result["outputs"]) == {"effect_allele_count"}
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "边界:" in report and "暂定" in report
    assert "不能据此开始、停止或调整药物" in report
    for rs, ea, other in PRINTED_PAIRS:
        assert f"| {rs} | {ea} | {other} |" in report
    assert not (out / "problems.json").exists()


@pytest.mark.parametrize("value,unit", [
    ("1", "mg/dL"), ("1", "%"), ("3", "1"), ("-1", "1"),
    ("0.5", "1"), ("nan", "1"), ("inf", "1"), ("AG", "1"), ("", "1"),
])
def test_invalid_input_exits_three(tmp_path, value, unit):
    data = rows()
    data[0] = (data[0][0], value, unit)
    proc, out = run(tmp_path, data)
    assert proc.returncode == 3, proc.stderr
    assert (out / "problems.json").exists()
    assert not (out / "result.json").exists()
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "边界:" in report
    assert "## 你的结果" not in report


def test_missing_locus_and_stale_output(tmp_path):
    assert run(tmp_path)[0].returncode == 0
    proc, out = run(tmp_path, rows()[:-1])
    assert proc.returncode == 3 and not (out / "result.json").exists()
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert any(p["key"] == "rs3893252_t_count" and p["kind"] == "missing" for p in problems)
    assert run(tmp_path)[0].returncode == 0
    assert not (out / "problems.json").exists()


def test_aliases_order_and_context_do_not_change_count(tmp_path):
    data = [(spec["aliases"][0], row[1], "1") for spec, row in
            zip(manifest()["inputs"], rows())]
    proc, out = run(tmp_path, list(reversed(data)), ("--age", "70", "--sex", "female"))
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())
    assert result["outputs"]["effect_allele_count"]["value"] == sum(int(r[1]) for r in rows())


def test_conflicting_duplicate(tmp_path):
    data = rows() + [(rows()[0][0], "2", "1")]
    proc, out = run(tmp_path, data)
    assert proc.returncode == 3 and not (out / "result.json").exists()


@pytest.mark.parametrize("extra", [("--age", "nan"), ("--age", "121"), ("--sex", "invalid")])
def test_invalid_context(tmp_path, extra):
    assert run(tmp_path, extra=extra)[0].returncode == 3
