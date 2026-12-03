"""Synthetic behavior checks; no numeric reproduction claim."""
from test_manifest import SCORE_KEYS, run_cli


def test_persistent_deficit_is_stable_not_normal(tmp_path):
    proc, out = run_cli(tmp_path, updates=dict(zip(SCORE_KEYS, (12, 7, 0))))
    assert proc.returncode == 0, proc.stderr
    report = (out / 'report.md').read_text()
    assert '**稳定**' in report
    assert '不代表认知正常' in report


def test_improving_does_not_claim_cure(tmp_path):
    proc, out = run_cli(tmp_path, updates=dict(zip(SCORE_KEYS, (12, 13, 19))))
    assert proc.returncode == 0, proc.stderr
    report = (out / 'report.md').read_text()
    assert '**改善**' in report
    assert '不等于疾病治愈' in report
