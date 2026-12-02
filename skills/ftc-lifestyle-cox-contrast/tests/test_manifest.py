"""Printed conditional contrasts, not invented multi-factor patient predictions.

S12 Model 8: Never 1.000 (ref.); Heavy 3.392 (2.792–4.122);
Sex 0.678 (0.597–0.770); LTPA 0.968 (0.941–0.995).
Supplementary methods: 1990 'less than ½ hour' = 0.25 hours,
walking = 4 METs, none = 0. Equal covariates cancel in a Cox ratio.
"""
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


def test_printed_s12_smoking_contrasts():
    # Every output below is a printed S12 Model 8 table cell. Codes are
    # transport labels, not ordinal quantities; all other contrasts are zero.
    for category, expected in enumerate([1.000, 1.265, 1.297, 1.693, 2.166, 3.392]):
        actual = report.contrast_from_differences(0, 0, 0, 0, 0, category, 0)
        assert math.isclose(actual, expected, abs_tol=1e-12)


def test_printed_sex_and_activity_contrasts():
    assert math.isclose(report.contrast_from_differences(1, 0, 0, 0, 0, 0, 0),
                        0.678, abs_tol=1e-12)
    # Printed questionnaire codes and MET weight yield a one-unit LTPA contrast.
    activity = report.activity_met_hours(dict(walking_h_week=0.25,
        brisk_walking_h_week=0, jogging_h_week=0, running_h_week=0))
    assert math.isclose(report.contrast_from_differences(0, activity, 0, 0, 0, 0, 0),
                        0.968, abs_tol=1e-12)


class ManifestTests(unittest.TestCase):
    def test_paper_smoking(self):
        test_printed_s12_smoking_contrasts()

    def test_paper_sex_activity(self):
        test_printed_sex_and_activity_contrasts()

    def test_manifest_units(self):
        manifest = json.loads((ROOT / "skill.json").read_text())
        specs = {x['key']: x for x in manifest['inputs'] if x['from'] == 'measurements'}
        self.assertEqual({k: x['unit'] for k, x in specs.items()}, presets.INPUT_UNITS)

    def test_frozen_table_matches_presets(self):
        with (ROOT/'references/s12-model8.csv').open() as f:
            table = {row['term']: float(row['hr']) for row in csv.DictReader(f)}
        for key, value in presets.HR.items():
            self.assertEqual(table[key], value)
        for key, value in zip(('never', 'occasional', 'former', 'light', 'medium', 'heavy'),
                              presets.SMOKING_HR):
            self.assertEqual(table[key], value)

    def test_activity_minutes_and_missing_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            run = self.run_cli(p, changes={'walking_h_week': (15, 'min')})
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads((p/'out/result.json').read_text())
            self.assertAlmostEqual(result['outputs']['ltpa_met_h_week']['value'], 1)
            # No independent combined prediction is claimed; isolate LTPA's printed HR.
            self.assertAlmostEqual(result['outputs']['conditional_hr']['value'] / 3.392, 0.968)
            run = self.run_cli(p, extra=['--reference', str(p/'absent.csv')])
            self.assertEqual(run.returncode, 3, run.stderr)
            self.assertFalse((p/'out/result.json').exists())

    def run_cli(self, folder, changes=None, targets=None, omit=None, extra=None):
        # Non-paper background values cancel; expected HR is the printed Heavy row.
        values = dict(walking_h_week=0, brisk_walking_h_week=0, jogging_h_week=0,
                      running_h_week=0, bmi_kg_m2=25, alcohol_g_day=0,
                      education_years=7, smoking_category=5)
        def write(path, data):
            with path.open('w') as f:
                writer = csv.writer(f); writer.writerow(['marker', 'value', 'unit'])
                for key, value in data.items():
                    if key == omit and path.name == 'current.csv': continue
                    row = [key, value, presets.INPUT_UNITS.get(key, '')]
                    if changes and key in changes and path.name == 'current.csv':
                        row[1:] = changes[key]
                    writer.writerow(row)
        current = folder / 'current.csv'; reference = folder / 'reference.csv'
        write(current, values); write(reference, dict(values, smoking_category=0))
        command = [sys.executable, str(ROOT/'scripts/personal_report.py'),
                   '--measurements', str(current), '--reference', str(reference),
                   '--sex', 'male', '--reference-sex', 'male', '--age', '60',
                   '--out', str(folder/'out')]
        if targets is not None:
            write(folder/'targets.csv', targets)
            command += ['--targets', str(folder/'targets.csv')]
        command += extra or []
        return subprocess.run(command, capture_output=True, text=True)

    def test_cli_printed_heavy_and_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            run = self.run_cli(p, targets={'smoking_category': 2})
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads((p/'out/result.json').read_text())
            self.assertAlmostEqual(result['outputs']['conditional_hr']['value'], 3.392)
            levers = json.loads((p/'out/levers.json').read_text())
            self.assertAlmostEqual(levers['targets']['conditional_hr'], 1.297)
            self.assertAlmostEqual(levers['levers'][0]['conditional_hr'], 1.297)
            text = (p/'out/report.md').read_text()
            self.assertLess(text.index('10.1007/'), text.index('你的条件相对危险比'))
            self.assertIn('边界：', text)
            self.assertIn('不能据此开始或停止用药', text)

    def test_bad_inputs_remove_stale_results(self):
        cases = [({'bmi_kg_m2': (25, 'mg/dL')}, None),
                 ({'bmi_kg_m2': (250, 'kg/m^2')}, None),
                 ({'smoking_category': (2.5, 'score')}, None),
                 ({'walking_h_week': (1, 'h')}, None),
                 ({'alcohol_g_day': ('NaN', 'g/d')}, None),
                 (None, 'education_years')]
        for changes, omit in cases:
            with self.subTest(changes=changes, omit=omit), tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp)
                self.assertEqual(self.run_cli(p).returncode, 0)
                run = self.run_cli(p, changes=changes, omit=omit)
                self.assertEqual(run.returncode, 3, run.stderr)
                self.assertTrue((p/'out/problems.json').exists())
                self.assertFalse((p/'out/result.json').exists())
                self.assertFalse((p/'out/levers.json').exists())
                text = (p/'out/report.md').read_text()
                self.assertNotIn('你的条件相对危险比', text)
                self.assertIn('10.1007/', text)

    def test_invalid_target_and_sex(self):
        for target, extra in [({'education_years': 16}, None),
                              ({'smoking_category': 0}, None),
                              ({'unknown': 1}, None),
                              ({'smoking_category': 9}, None),
                              (None, ['--sex', 'invalid']),
                              (None, ['--age', 'not-a-number'])]:
            with self.subTest(target=target, extra=extra), tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp)
                run = self.run_cli(p, targets=target, extra=extra)
                self.assertEqual(run.returncode, 3, run.stderr)
                self.assertFalse((p/'out/result.json').exists())


if __name__ == '__main__':
    unittest.main()
