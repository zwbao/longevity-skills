"""Published constants and implementation checks, not patient-level validation."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import presets
import personal_report as report


class ManifestTests(unittest.TestCase):
    def test_printed_figure_s4_age_bands(self):
        # Supplemental Data 1 p19, Figure S4A: Age 10 -> b; 12,13,15,17 -> c; 26 -> d.
        # This checks refactoring only, not a printed final subgroup prediction.
        for age, band in [(10, 'b'), (12, 'c'), (13, 'c'), (15, 'c'), (17, 'c'), (26, 'd')]:
            self.assertEqual(presets.age_band(age), band)

    def test_manifest_keys_units(self):
        specs = [s for s in report.MANIFEST['inputs'] if s['from'] == 'measurements']
        self.assertEqual({s['key'] for s in specs}, set(presets.INPUT_KEYS.values()))
        self.assertTrue(all(s['unit'] == '1' for s in specs))
        self.assertEqual(len(presets.PROTOTYPES), 95)
        self.assertEqual(len(presets.FEATURES), 172)

    def test_printed_prototype_fixed_point(self):
        # S2, SOM profiles row 2: DISTRICT d01, REGION Reference, X 0, Y 0.
        # A model prototype is NOT an independent person's worked example.
        p = presets.PROTOTYPES[0]
        result = report.match_profile({k: float(p[k]) for k in presets.FEATURES})
        self.assertEqual(result['district'], 'd01')
        self.assertEqual(result['subgroup'], 'Reference')
        self.assertEqual(result['map_x'], 0)
        self.assertEqual(result['map_y'], 0)

    def fixture(self, age=30):
        # Synthetic input chosen to hit the printed d01 prototype exactly.
        # This inverse construction is test data, never a fitted model constant.
        band = presets.age_band(age)
        p = presets.PROTOTYPES[0]
        result = {}
        for feature in presets.band_features(band):
            module = feature.split('.', 1)[1]
            members = presets.MODULES[module]
            total = sum(w for _, w in members)
            for variable, weight in members:
                result[presets.INPUT_KEYS[variable]] = float(p[feature]) / total
        return result

    def invoke(self, folder, values, bad_unit=None):
        path = folder / 'input.csv'
        with path.open('w') as f:
            w = csv.writer(f); w.writerow(['marker', 'value', 'unit'])
            for i, (key, value) in enumerate(values.items()):
                w.writerow([key, value, bad_unit if i == 0 and bad_unit else '1'])
        return subprocess.run([sys.executable, str(ROOT/'scripts/personal_report.py'),
            '--measurements', str(path), '--age', '30', '--sex', 'female', '--out', str(folder/'out')],
            capture_output=True, text=True)

    def test_cli_result_and_reject_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            values = self.fixture()
            done = self.invoke(folder, values)
            self.assertEqual(done.returncode, 0, done.stderr)
            out = json.loads((folder/'out/result.json').read_text())['outputs']
            self.assertEqual(out['district']['value'], 'd01')
            self.assertEqual(out['subgroup']['value'], 'Reference')
            self.assertEqual(out['map_x']['value'], 0)
            for kind in ['unit', 'range', 'missing']:
                v = dict(values)
                if kind == 'range': v[next(iter(v))] = 1000000
                if kind == 'missing': del v[next(iter(v))]
                done = self.invoke(folder, v, 'mmol/L' if kind == 'unit' else None)
                self.assertEqual(done.returncode, 3, done.stderr)
                self.assertTrue((folder/'out/problems.json').exists())
                self.assertFalse((folder/'out/result.json').exists())
                text = (folder/'out/report.md').read_text()
                self.assertIn('论文卡片', text)
                self.assertIn('边界', text)
                self.assertNotIn('你的分组：', text)


if __name__ == '__main__':
    unittest.main()
