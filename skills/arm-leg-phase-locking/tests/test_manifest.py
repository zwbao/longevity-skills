"""Synthetic engineering tests, NOT reproduction of a printed patient example.

Methods 5.2.4 / Fig. 2 define endpoints PLV = 1 and PLV = 0. The
periodic signals below are constructed, not printed data. No validation
example is claimed: Appendix A3 only prints population summaries.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())


def synthetic_rows(frequency=1, count=1000, rate=100):
    t = np.arange(count) / rate
    return np.column_stack((t, np.cos(2 * np.pi * t),
                            .5 * np.cos(2 * np.pi * frequency * t + .4)))


def run(tmp_path, rows=None, headers=None, protocol=presets.PROTOCOL, age=None):
    out = tmp_path / "out"
    args = [sys.executable, str(ROOT / "scripts/personal_report.py"), "--out", str(out)]
    if rows is not None:
        path = tmp_path / "signals.csv"
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(headers or presets.MEASUREMENT_KEYS)
            w.writerows(rows)
        args += ["--measurements", str(path)]
    if protocol is not None:
        args += ["--protocol", protocol]
    if age is not None:
        args += ["--age", age]
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, out


def test_manifest_scope_units_and_draft():
    specs = {x["key"]: x for x in MANIFEST["inputs"] if x["from"] == "measurements"}
    assert tuple(specs) == presets.MEASUREMENT_KEYS
    assert {k: v["unit"] for k, v in specs.items()} == presets.INPUT_UNITS
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["validation"]["gap_zh"].startswith("预印本，未经同行评审")
    assert not MANIFEST["validation"].get("examples")


@pytest.mark.parametrize("frequency,expected", [(1, 1), (2, 0)])
def test_synthetic_mathematical_endpoints(tmp_path, frequency, expected):
    proc, out = run(tmp_path, synthetic_rows(frequency))
    assert proc.returncode == 0, proc.stderr
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert result["arm_leg_plv"]["value"] == pytest.approx(expected, abs=1e-12)
    assert result["sample_count"]["value"] == 1000
    report = (out / "report.md").read_text()
    assert report.index("## 论文卡片") < report.index("## 你的结果")
    assert "预印本，未经同行评审" in report
    assert report.rstrip().endswith(presets.BOUNDARY)
    assert not (out / "problems.json").exists()


@pytest.mark.parametrize("case", [
    "missing_file", "empty", "missing_column", "wrong_unit", "duplicate_column", "extra_column",
    "out_of_range", "nan", "blank", "uneven_time", "repeated_time", "nonzero_start",
    "unsupported_rate", "constant", "zero", "zero_envelope", "too_short",
    "missing_protocol", "wrong_protocol", "bad_age", "unreadable",
])
def test_invalid_input_exits_three_without_readout(tmp_path, case):
    rows = synthetic_rows().astype(object).tolist()
    headers = list(presets.MEASUREMENT_KEYS)
    protocol, age = presets.PROTOCOL, None
    if case == "missing_file": rows = None
    elif case == "empty": rows = []
    elif case == "missing_column":
        headers = headers[:2]
        rows = [r[:2] for r in rows]
    elif case == "wrong_unit": headers[1] = "arm_swing_deg"
    elif case == "duplicate_column": headers[2] = headers[1]
    elif case == "extra_column":
        headers.append("unknown")
        rows = [r + [0] for r in rows]
    elif case == "out_of_range": rows[4][1] = 30
    elif case == "nan": rows[4][1] = "nan"
    elif case == "blank": rows[4][1] = ""
    elif case == "uneven_time": rows[4][0] += .001
    elif case == "repeated_time": rows[4][0] = rows[3][0]
    elif case == "nonzero_start": rows[0][0] = -.01
    elif case == "unsupported_rate": rows = synthetic_rows(rate=50).tolist()
    elif case in ("constant", "zero"):
        for r in rows: r[1] = 1 if case == "constant" else 0
    elif case == "zero_envelope":
        for r in rows: r[1] += 1
    elif case == "too_short": rows = rows[:2]
    elif case == "missing_protocol": protocol = None
    elif case == "wrong_protocol": protocol = "raw-imu"
    elif case == "bad_age": age = "nan"
    elif case == "unreadable": rows[4][1] = "not-a-number"
    proc, out = run(tmp_path, rows, headers, protocol, age)
    assert proc.returncode == 3, proc.stderr
    assert json.loads((out / "problems.json").read_text())["problems"]
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert all(x["value"] is None for x in result.values())
    report = (out / "report.md").read_text()
    assert "## 论文卡片" in report and "## 你的结果" not in report
    assert report.rstrip().endswith(presets.BOUNDARY)


def test_sample_rates_and_stale_outputs(tmp_path):
    proc, out = run(tmp_path, synthetic_rows(count=2000, rate=200))
    assert proc.returncode == 0, proc.stderr
    proc, out = run(tmp_path, synthetic_rows(), protocol=None)
    assert proc.returncode == 3
    assert all(x["value"] is None for x in json.loads((out / "result.json").read_text())["outputs"].values())
    proc, out = run(tmp_path, synthetic_rows())
    assert proc.returncode == 0
    assert not (out / "problems.json").exists()


def test_fft_formula_matches_direct_dft_without_extra_preprocessing():
    # Independent DFT implementation of the analytic signal, not a paper example.
    # Offset and odd N ensure accidental demeaning/padding changes the answer.
    rows = synthetic_rows(count=15)
    a, b = rows[:, 1] + .2, rows[:, 2] - .1
    n = len(a)
    matrix = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    weights = np.zeros(n)
    weights[0] = 1
    weights[1:(n + 1) // 2] = 2
    za = matrix.conj().T @ (weights * (matrix @ a)) / n
    zb = matrix.conj().T @ (weights * (matrix @ b)) / n
    expected = abs(np.mean((za / abs(za)) * np.conj(zb / abs(zb))))
    assert presets.phase_locking_value(a, b) == pytest.approx(expected, abs=1e-12)
