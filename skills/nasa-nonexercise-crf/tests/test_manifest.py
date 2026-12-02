"""Jurca et al. 2005: printed expectations, including the unresolved example."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets


class ManifestTests(unittest.TestCase):
    @unittest.expectedFailure
    def test_printed_example_unresolved(self):
        # p.191: male, age 45, 193 pounds (87.7 kg), 68 inches (172 cm),
        # resting HR 72, Level 2; printed answer 9.02 METs.
        # Figure 1 explicitly prints the imperial BMI multiplier 703.
        # No constants are fitted to make this example pass. Validation is draft.
        value = report.evaluate(45, 'male', {
            'bmi_kg_m2': 193 * 703 / 68**2,
            'resting_hr_bpm': 72, 'activity_level': 2,
        })['estimated_crf_mets']
        self.assertAlmostEqual(value, 9.02, delta=0.005)

    def test_draft_preserves_example_gap(self):
        manifest = json.loads((ROOT / 'skill.json').read_text())
        self.assertEqual(manifest['validation']['status'], 'draft')
        self.assertEqual(manifest['inputs_status'], 'draft')
        for bmi in (193 * 703 / 68**2, 87.7 / 1.72**2):
            value = report.evaluate(45, 'male', {
                'bmi_kg_m2': bmi, 'resting_hr_bpm': 72, 'activity_level': 2,
            })['estimated_crf_mets']
            self.assertGreater(abs(value - 9.02), 0.005)

    def test_printed_activity_scores_and_coefficients(self):
        # Figure 1, Step 1; partial scores are not a reproduced total example.
        for level, score in zip(range(1, 6), [0.00, 0.32, 1.06, 1.76, 3.03]):
            got = report.evaluate(45, 'male', {
                'bmi_kg_m2': 193 * 703 / 68**2,
                'resting_hr_bpm': 72, 'activity_level': level,
            })
            self.assertEqual(got['activity_score_mets'], score)
        # Table 5 NASA column, not reconstructed constants.
        self.assertEqual(presets.COEFFICIENTS, {
            'intercept': 18.07, 'sex': 2.77, 'age': -0.10,
            'bmi_kg_m2': -0.17, 'resting_hr_bpm': -0.03,
        })

    def run_cli(self, d, rows, age='45', sex='male', targets=None):
        path = d / 'measurements.csv'
        path.write_text('marker,value,unit\n' + rows)
        args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
                '--measurements', str(path), '--out', str(d / 'out')]
        if age is not None:
            args += ['--age', age]
        if sex is not None:
            args += ['--sex', sex]
        if targets is not None:
            path = d / 'targets.csv'
            path.write_text('marker,value,unit\n' + targets)
            args += ['--targets', str(path)]
        return subprocess.run(args, capture_output=True, text=True)

    def test_units_result_and_targets(self):
        manifest = json.loads((ROOT / 'skill.json').read_text())
        specs = {x['key']: x for x in manifest['inputs']}
        for key, unit in presets.INPUT_UNITS.items():
            self.assertEqual(specs[key]['unit'], unit)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            p = self.run_cli(d, 'BMI,25,kg/m2\n静息心率,72,次/分钟\n活动等级,2,1\n',
                             targets='活动等级,3,1\nBMI,24,kg/m^2\n')
            self.assertEqual(p.returncode, 0, p.stderr)
            result = json.loads((d / 'out/result.json').read_text())['outputs']
            # Expected expression uses the printed Figure 1 terms.
            expected = 18.07 + 2.77 - 0.10 * 45 - 0.17 * 25 - 0.03 * 72 + 0.32
            self.assertAlmostEqual(result['estimated_crf_mets']['value'], expected)
            self.assertAlmostEqual(result['estimated_vo2_ml_kg_min']['value'], expected * 3.5)
            text = (d / 'out/report.md').read_text()
            self.assertLess(text.index('论文卡片'), text.index('你的结果'))
            self.assertIn(presets.BOUNDARY, text)
            self.assertIn('尚未复现', text)
            levers = json.loads((d / 'out/levers.json').read_text())
            self.assertEqual(len(levers['sensitivity']), 5)
            self.assertEqual(len(levers['levers']), 2)
            self.assertAlmostEqual(levers['targets']['estimated_crf_mets_delta'], 1.06 - 0.32 + 0.17)
            self.assertEqual(levers['sensitivity'][-1]['kind'], 'categorical')
            # A later run without targets must not retain old targets.
            self.assertEqual(self.run_cli(d, 'BMI,25,kg/m^2\nRHR,72,bpm\n活动等级,2,1\n').returncode, 0)
            self.assertEqual(json.loads((d / 'out/levers.json').read_text())['levers'], [])

    def test_invalid_inputs_clear_outputs(self):
        good = 'BMI,25,kg/m^2\nRHR,72,bpm\n活动等级,2,1\n'
        cases = [
            (good.replace('kg/m^2', 'kg'), '45', 'male', None),
            (good.replace('25,', '250,'), '45', 'male', None),
            (good.replace('72,', 'NaN,'), '45', 'male', None),
            (good.replace('2,1', '2.5,1'), '45', 'male', None),
            (good.replace('2,1', '0,1'), '45', 'male', None),
            ('BMI,25,kg/m^2\n', '45', 'male', None),
            ('', '45', 'male', None),
            (good, None, 'male', None), (good, 'abc', 'male', None),
            (good, 'NaN', 'male', None), (good, '19', 'male', None),
            (good, '71', 'male', None), (good, '45', None, None),
            (good, '45', 'unknown', None),
            (good, '45', 'male', '活动等级,2.5,1\n'),
            (good, '45', 'male', 'age,35,a\n'),
            (good, '45', 'male', ''),
            (good + 'bmi_kg_m2,26,kg/m^2\n', '45', 'male', None),
        ]
        for rows, age, sex, targets in cases:
            with self.subTest(rows=rows, age=age, sex=sex, targets=targets), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                self.assertEqual(self.run_cli(d, good).returncode, 0)
                p = self.run_cli(d, rows, age, sex, targets)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertTrue((d / 'out/problems.json').exists())
                self.assertFalse((d / 'out/result.json').exists())
                self.assertFalse((d / 'out/levers.json').exists())
                text = (d / 'out/report.md').read_text()
                self.assertIn('论文卡片', text)
                self.assertNotIn('你的结果', text)


if __name__ == '__main__':
    unittest.main()
