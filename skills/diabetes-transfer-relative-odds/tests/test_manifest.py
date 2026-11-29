"""Printed single-term contrasts, not invented patient prediction examples.

S11 CHARLS: Age 0.987; Female 1.643; Ever Smoked 1.023.
S12 White: Smoking: Former 0.530; Smoking: Never 0.471; BMI 0.997.
Continuous terms mean a one-unit increment, categorical terms use the
reference levels confirmed by the authors' 01_setup_and_detection.r.
Absolute ages/BMI below only anchor these contrasts; no patient is printed.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report


def test_s11_charls_printed_single_terms():
    ref = {'age_years': 65, 'female': 0, 'smoking_status': 2}
    assert report.relative_odds('gateway-charls', {**ref, 'age_years': 66}, ref) == pytest.approx(0.987, abs=1e-12)
    assert report.relative_odds('gateway-charls', {**ref, 'female': 1}, ref) == pytest.approx(1.643, abs=1e-12)
    assert report.relative_odds('gateway-charls', {**ref, 'smoking_status': 0}, ref) == pytest.approx(1.023, abs=1e-12)


def test_s12_white_printed_single_terms():
    ref = {'age_years': 65, 'female': 0, 'smoking_status': 0, 'bmi_kg_m2': 30, 'education': 1}
    assert report.relative_odds('hrs-white', {**ref, 'smoking_status': 1}, ref) == pytest.approx(0.530, abs=1e-12)
    assert report.relative_odds('hrs-white', {**ref, 'smoking_status': 2}, ref) == pytest.approx(0.471, abs=1e-12)
    assert report.relative_odds('hrs-white', {**ref, 'bmi_kg_m2': 31}, ref) == pytest.approx(0.997, abs=1e-12)


def test_manifest_retains_preprint_and_limited_validation():
    m = json.loads((ROOT / 'skill.json').read_text())
    assert m['tier'] == 'A'
    assert m['validation']['status'] == 'draft'
    assert m['validation']['gap_zh'].startswith('预印本，未经同行评审')
    assert len(m['validation']['examples']) == 2
    assert m['entry']['targets_flag'] == '--targets'
