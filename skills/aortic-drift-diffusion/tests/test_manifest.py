"""Printed threshold reproduction plus clearly separate synthetic contract checks."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets
from personal_report import evaluate, thresholds

MANIFEST = json.loads((ROOT / 'skill.json').read_text())


class ManifestTests(unittest.TestCase):
    def test_paper_chi_square_thresholds(self):
        # Section II.E, PDF p.5: χ²(0.05, 2) ≈ 5.99; χ²(0.05, 1) ≈ 3.84.
        # This reproduces the printed distribution calculation, NOT a patient.
        one, two = thresholds(0.05)
        self.assertAlmostEqual(two, 5.99, delta=0.005)
        self.assertAlmostEqual(one, 3.84, delta=0.005)

    def run_report(self, directory, rows=None, age='50', sex='female'):
        directory = Path(directory)
        source = directory / 'measurements.csv'
        source.write_text('marker,value,unit\n' + (rows if rows is not None else
            'aortic_area_ratio,1,1\naortic_curvature_ratio,1,1\n'))
        command = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
                   '--measurements', str(source), '--out', str(directory / 'out')]
        if age is not None:
            command += ['--age', age]
        if sex is not None:
            command += ['--sex', sex]
        return subprocess.run(command, capture_output=True, text=True), directory / 'out'

    def test_manifest_units_and_preprint_status(self):
        specs = {s['key']: s for s in MANIFEST['inputs']}
        for key, unit in presets.INPUT_UNITS.items():
            self.assertEqual(specs[key]['unit'], unit)
        self.assertEqual(specs['age']['range'], [4, 99])
        self.assertEqual(MANIFEST['validation']['status'], 'draft')
        self.assertTrue(MANIFEST['validation']['gap_zh'].startswith('预印本，未经同行评审'))
        self.assertTrue(MANIFEST['validation']['examples'])

    def test_full_precision_constants_agree_with_table_i(self):
        # Table I is rounded; notebook cells 42/43 publish the precise constants.
        printed = {
            'female_child': (0.1810, 2.5886, 0.0357, 0.0005),
            'female_adult': (0.4739, -18.1741, 0.0064, 0.0002),
            'male_child': (0.0811, -0.3896, 0.0392, 0.0003),
            'male_adult': (0.5539, 7.0672, 0.0110, 0.0005),
            'shape': (0.6346, -12.1986, 0.0054, 0.0005),
        }
        for key, values in printed.items():
            for actual, expected in zip(presets.PARAMETERS[key], values):
                self.assertAlmostEqual(actual, expected, delta=0.0001)

    def test_result_formula_and_paper_card(self):
        # Synthetic input. Independent expressions from Eqs.9–11, not a paper example.
        with tempfile.TemporaryDirectory() as d:
            result, out = self.run_report(d)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads((out / 'result.json').read_text())['outputs']
            ma = 0.4738615703893748 + 0.006380673782015899 * (50 + 18.17414373807722)
            va = 2 * 0.00020008985416206752 * (50 + 18.17414373807722)
            mk = 0.634593353845416 + 0.005381811886641603 * (50 + 12.198614353219774)
            vk = 2 * 0.0005087419979475136 * (50 + 12.198614353219774)
            expected = (1 - ma)**2 / va + (1 - mk)**2 / vk
            self.assertAlmostEqual(payload['mahalanobis_squared']['value'], expected)
            self.assertAlmostEqual(payload['area_z']['value'], (1 - ma) / math.sqrt(va))
            self.assertAlmostEqual(payload['shape_z']['value'], (1 - mk) / math.sqrt(vk))
            self.assertAlmostEqual(payload['reference_tail_probability']['value'], math.exp(-expected / 2))
            self.assertEqual(set(payload), {s['key'] for s in MANIFEST['outputs']})
            report = (out / 'report.md').read_text()
            self.assertLess(report.index('论文卡片'), report.index('你的结果'))
            self.assertIn(presets.BOUNDARY, report)
            self.assertIn('预印本，未经同行评审', report)
            self.assertIn('不是患病概率', report)

    def test_age_regimes_and_shared_shape_model(self):
        # Synthetic boundary checks: at 19 use adult model, shape stays shared.
        for sex in ('female', 'male'):
            for age, regime in ((4, 'child'), (18.999, 'child'), (19, 'adult'), (99, 'adult')):
                r = evaluate(1, 1, age, sex)
                x0, t0, beta, alpha = presets.PARAMETERS[f'{sex}_{regime}']
                self.assertAlmostEqual(r['area_mean_ratio'], x0 + beta * (age - t0))
                self.assertAlmostEqual(r['area_sd_ratio']**2, 2 * alpha * (age - t0))
                self.assertEqual(r['size_regime'], regime)
                self.assertEqual(r['shape_mean_ratio'], evaluate(1, 1, age, 'male')['shape_mean_ratio'])

    def test_aliases(self):
        for rows, sex in [
            ('归一化主动脉表面积,1,1\n归一化积分高斯曲率波动,1,1\n', '女'),
            ('SurfaceArea_Norm_mean,1,1\nIntGaussian_Fluct_Norm_mean,1,1\n', 'F'),
        ]:
            with tempfile.TemporaryDirectory() as d:
                result, out = self.run_report(d, rows, sex=sex)
                self.assertEqual(result.returncode, 0, result.stderr)
                payload = json.loads((out / 'result.json').read_text())['outputs']
                self.assertAlmostEqual(payload['mahalanobis_squared']['value'],
                                       evaluate(1, 1, 50, 'female')['mahalanobis_squared'])

    def test_wrong_missing_and_out_of_range_inputs_exit_three(self):
        valid = 'aortic_area_ratio,1,1\naortic_curvature_ratio,1,1\n'
        cases = [
            ('aortic_area_ratio,1,cm\naortic_curvature_ratio,1,1\n', '50', 'female'),
            ('aortic_area_ratio,243.2,1\naortic_curvature_ratio,1,1\n', '50', 'female'),
            ('aortic_area_ratio,1,1\naortic_curvature_ratio,0.0017,1\n', '50', 'female'),
            ('aortic_area_ratio,1,1\n', '50', 'female'),
            ('aortic_area_ratio,nan,1\naortic_curvature_ratio,1,1\n', '50', 'female'),
            ('aortic_area_ratio,1,%\naortic_curvature_ratio,1,1\n', '50', 'female'),
            (valid + 'aortic_area_ratio,2,1\n', '50', 'female'),
            (valid, None, 'female'), (valid, '3', 'female'), (valid, '100', 'male'),
            (valid, 'nan', 'male'), (valid, 'fifty', 'male'),
            (valid, '50', None), (valid, '50', 'unknown'),
        ]
        for rows, age, sex in cases:
            with self.subTest(rows=rows, age=age, sex=sex), tempfile.TemporaryDirectory() as d:
                self.run_report(d)  # Ensure failure removes a stale success result.
                result, out = self.run_report(d, rows, age, sex)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertTrue(json.loads((out / 'problems.json').read_text())['problems'])
                self.assertFalse((out / 'result.json').exists())
                report = (out / 'report.md').read_text()
                self.assertIn('论文卡片', report)
                self.assertIn(presets.BOUNDARY, report)
                self.assertNotIn('你的结果', report)

    def test_missing_or_unreadable_measurement_file(self):
        with tempfile.TemporaryDirectory() as d:
            for path in (None, str(Path(d) / 'missing.csv')):
                cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
                       '--age', '50', '--sex', 'male', '--out', d]
                if path:
                    cmd += ['--measurements', path]
                result = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertTrue((Path(d) / 'problems.json').exists())


if __name__ == '__main__':
    unittest.main()
