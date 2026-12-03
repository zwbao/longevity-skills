"""Jurca 2005: printed Figure 1 scores and the unresolved p191 example."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
from presets import INPUT_UNITS, ACTIVITY_SCORES, COEFFICIENTS


class ManifestTests(unittest.TestCase):
    @unittest.expectedFailure
    def test_printed_worked_example_unresolved(self):
        # p191 prints: 45-year-old male, 87.7 kg, 172 cm, 72 beats/min,
        # Level 2, 9.02 METs. Retain this assertion as an explicit known gap.
        # 0.005 is half the printed output's last decimal place.
        values = {'bmi_kg_m2': 87.7 / 1.72 ** 2,
                  'resting_hr_per_min': 72, 'activity_level': 2}
        self.assertAlmostEqual(report.calculate(values, 45, 'male')['estimated_crf_met'],
                               9.02, delta=0.005)

    def test_figure1_activity_terms(self):
        # Figure 1 STEP 1: Level 1–5 scores, not a successful total MET example.
        self.assertEqual([ACTIVITY_SCORES[i] for i in range(1, 6)],
                         [0.00, 0.32, 1.06, 1.76, 3.03])

    def test_manifest_units_and_draft(self):
        manifest = json.loads((ROOT / 'skill.json').read_text())
        self.assertEqual({s['key']: s.get('unit', '') for s in manifest['inputs']}, INPUT_UNITS)
        self.assertEqual(manifest['validation']['status'], 'draft')
        self.assertEqual(COEFFICIENTS, {'intercept': 18.07, 'sex': 2.77,
                         'age': -0.10, 'bmi_kg_m2': -0.17, 'resting_hr_per_min': -0.03})

    def cli(self, folder, raw=None, age='45', sex='male', targets=None):
        path = folder / 'input.csv'
        path.write_text(raw if raw is not None else
                        f'marker,value,unit\nBMI,{87.7/1.72**2},kg/m^2\n静息心率,72,/min\n活动等级,2,score\n')
        cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
               '--measurements', str(path), '--out', str(folder / 'out')]
        for flag, value in [('--age', age), ('--sex', sex)]:
            if value is not None:
                cmd += [flag, value]
        if targets is not None:
            target = folder / 'targets.csv'
            target.write_text(targets)
            cmd += ['--targets', str(target)]
        return subprocess.run(cmd, text=True, capture_output=True)

    def test_cli_result_and_target_terms(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            run = self.cli(folder, targets='marker,value,unit\n活动等级,3,score\nBMI,25,kg/m^2\n')
            self.assertEqual(run.returncode, 0, run.stderr)
            out = json.loads((folder / 'out/result.json').read_text())['outputs']
            # Arithmetic contract from printed constants; not a validation example.
            formula = 18.07 + 2.77 - 0.10*45 - 0.17*(87.7/1.72**2) - 0.03*72 + 0.32
            self.assertAlmostEqual(out['estimated_crf_met']['value'], formula)
            self.assertAlmostEqual(out['estimated_vo2_ml_kg_min']['value'], formula*3.5)
            self.assertEqual(out['activity_score_met']['value'], 0.32)
            levers = json.loads((folder / 'out/levers.json').read_text())
            activity = next(x for x in levers['levers'] if x['key'] == 'activity_level')
            self.assertAlmostEqual(activity['delta']['estimated_crf_met'], 1.06-0.32)
            self.assertEqual(len(levers['sensitivity']), 5)
            self.assertAlmostEqual(levers['targets']['delta']['estimated_crf_met'],
                                   -0.17*(25-87.7/1.72**2)+1.06-0.32)
            text = (folder / 'out/report.md').read_text()
            self.assertLess(text.index('论文卡片'), text.index('你的结果'))
            self.assertIn('边界：', text)
            self.assertIn('暂定', text)

    def test_input_errors_clear_outputs(self):
        base = 'marker,value,unit\nbmi_kg_m2,25,kg/m^2\nresting_hr_per_min,72,/min\nactivity_level,2,score\n'
        cases = [
            {'raw': base.replace('25,kg/m^2', '25,kg')},
            {'raw': base.replace('25,kg/m^2', '250,kg/m^2')},
            {'raw': base.replace('72,/min', 'nan,/min')},
            {'raw': base.replace('activity_level,2,score', 'activity_level,2.5,score')},
            {'raw': 'marker,value,unit\nbmi_kg_m2,25,kg/m^2\n'},
            {'age': None}, {'age': 'nan'}, {'age': '19'}, {'age': '71'},
            {'sex': None}, {'sex': 'unknown'},
            {'targets': 'marker,value,unit\n活动等级,2.5,score\n'},
            {'targets': 'marker,value,unit\nBMI,25,kg\n'},
            {'targets': 'marker,value,unit\nunknown,1,1\n'},
            {'targets': 'marker,value,unit\n'},
        ]
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                self.assertEqual(self.cli(folder).returncode, 0)
                run = self.cli(folder, **case)
                self.assertEqual(run.returncode, 3, run.stderr)
                self.assertTrue(json.loads((folder/'out/problems.json').read_text())['problems'])
                self.assertFalse((folder/'out/result.json').exists())
                self.assertFalse((folder/'out/levers.json').exists())
                text = (folder/'out/report.md').read_text()
                self.assertIn('论文卡片', text)
                self.assertIn('边界', text)
                self.assertNotIn('你的结果', text)

    def test_sex_contrast_and_discrete_targets(self):
        values = {'bmi_kg_m2': 25, 'resting_hr_per_min': 72, 'activity_level': 1}
        self.assertAlmostEqual(report.calculate(values, 45, 'male')['estimated_crf_met'] -
                               report.calculate(values, 45, 'female')['estimated_crf_met'], 2.77)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(self.cli(folder, sex='女').returncode, 0)
            self.assertEqual(self.cli(folder, targets='marker,value,unit\n活动等级,5,score\n').returncode, 0)
            levers = json.loads((folder/'out/levers.json').read_text())
            self.assertAlmostEqual(levers['targets']['delta']['estimated_crf_met'], 3.03-0.32)


if __name__ == '__main__':
    unittest.main()
