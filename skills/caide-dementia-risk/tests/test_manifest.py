"""Printed expectations: Kivipelto et al., Lancet Neurol 2006, Table 4, p738.

Table 4 specifies categories rather than exact measurements. The numeric
representatives below lie in those printed categories; they are not patient
observations. Expected totals and probabilities are transcribed, not generated.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / 'skill.json').read_text())

# Table 4 columns: low model 1/2, intermediate model 1/2, high model 1/2.
# Printed totals: 0, 0, 10, 10, 15, 18.
# Printed risk percentages: 0·13, 0·09, 6·91, 4·06, 35·55, 48·93.
LOW = dict(age=46, sex=0, education_years=10, sbp_mmhg=140,
           bmi_kg_m2=30, tc_mmol_l=6.5, active=1, apoe_e4=0)
MID = dict(age=50, sex=0, education_years=8, sbp_mmhg=150,
           bmi_kg_m2=30, tc_mmol_l=7, active=0, apoe_e4=0)
HIGH = dict(age=54, sex=1, education_years=6, sbp_mmhg=150,
            bmi_kg_m2=31, tc_mmol_l=7, active=0, apoe_e4=1)


def test_table4_printed_examples():
    cases = [(LOW, 1, 0, 0.13), (LOW, 2, 0, 0.09),
             (MID, 1, 10, 6.91), (MID, 2, 10, 4.06),
             (HIGH, 1, 15, 35.55), (HIGH, 2, 18, 48.93)]
    for inputs, model, score, expected in cases:
        actual = report.calculate(inputs, model)
        assert actual['caide_score'] == score
        # Table 4 prints two decimal places in percent.
        assert math.isclose(actual['dementia_20y_pct'], expected, rel_tol=0, abs_tol=0.005)


class ManifestTests(unittest.TestCase):
    def test_manifest_units(self):
        specs = {s['key']: s for s in MANIFEST['inputs']}
        self.assertEqual(set(specs), set(presets.INPUT_UNITS))
        for key, unit in presets.INPUT_UNITS.items():
            self.assertEqual(specs[key].get('unit', ''), unit)

    def run_cli(self, directory, values=None, model=1, targets=None, age='50', sex='female'):
        values = dict(MID if values is None else values)
        path = Path(directory) / 'measurements.csv'
        rows = ['marker,value,unit']
        for key, value in values.items():
            if key not in ('age', 'sex'):
                unit = presets.INPUT_UNITS[key]
                if isinstance(value, tuple):
                    value, unit = value
                rows.append(f'{key},{value},{unit}')
        path.write_text('\n'.join(rows))
        out = Path(directory) / 'out'
        cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
               '--measurements', str(path), '--model', str(model), '--out', str(out)]
        if age is not None:
            cmd += ['--age', age]
        if sex is not None:
            cmd += ['--sex', sex]
        if targets is not None:
            target_file = Path(directory) / 'targets.csv'
            target_file.write_text(targets)
            cmd += ['--targets', str(target_file)]
        result = subprocess.run(cmd, text=True, capture_output=True)
        return result, out

    def test_cli_printed_intermediate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, out = self.run_cli(tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            result = json.loads((out / 'result.json').read_text())['outputs']
            self.assertEqual(result['caide_score']['value'], 10)
            self.assertAlmostEqual(result['dementia_20y_pct']['value'], 6.91, delta=0.005)
            text = (out / 'report.md').read_text()
            self.assertLess(text.index('## 论文卡片'), text.index('## 个人结果'))
            self.assertIn('边界:', text)
            self.assertIn('不能据此开始或停用药物', text)
            self.assertTrue((out / 'levers.json').exists())

    def test_invalid_inputs_exit3_and_clear_stale_results(self):
        cases = [dict(MID, tc_mmol_l=(7, 'mmHg')), dict(MID, sbp_mmhg=500),
                 dict(MID, active=0.5), dict(MID, education_years=6.5),
                 dict(MID, bmi_kg_m2='nan'), {k:v for k,v in MID.items() if k!='tc_mmol_l'}]
        for bad in cases:
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(self.run_cli(tmp)[0].returncode, 0)
                p, out = self.run_cli(tmp, bad)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertTrue((out / 'problems.json').exists())
                self.assertFalse((out / 'result.json').exists())
                self.assertFalse((out / 'levers.json').exists())
                self.assertNotIn('模型估计概率：', (out / 'report.md').read_text())

    def test_apoe_model_requires_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            values = {k:v for k,v in MID.items() if k!='apoe_e4'}
            p, out = self.run_cli(tmp, values, model=2)
            self.assertEqual(p.returncode, 3, p.stderr)
            self.assertIn('apoe_e4', (out / 'problems.json').read_text())
            self.assertEqual(self.run_cli(tmp, values, model=1)[0].returncode, 0)

    def test_bad_or_missing_profile(self):
        for age, sex in [('38','female'), ('65','male'), ('nan','female'),
                         (None,'female'), ('50',None), ('50','unknown')]:
            with self.subTest(age=age,sex=sex), tempfile.TemporaryDirectory() as tmp:
                p, out = self.run_cli(tmp, age=age, sex=sex)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertTrue((out / 'problems.json').exists())

    def test_unit_conversion_preserves_printed_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            converted = dict(MID, tc_mmol_l=(7 * 38.665, 'mg/dL'),
                             sbp_mmhg=(150 / 7.500617, 'kPa'))
            p, out = self.run_cli(tmp, converted)
            self.assertEqual(p.returncode, 0, p.stderr)
            r = json.loads((out / 'result.json').read_text())['outputs']
            self.assertEqual(r['caide_score']['value'], 10)
            self.assertAlmostEqual(r['dementia_20y_pct']['value'], 6.91, delta=0.005)

    def test_table2_thresholds(self):
        # Table 2: <=140, <=30 and <=6.5 score 0 in both models.
        for model in (1,2):
            base = report.calculate(LOW, model)
            self.assertEqual(base['sbp_points'], 0)
            self.assertEqual(base['bmi_points'], 0)
            self.assertEqual(base['cholesterol_points'], 0)
            for key, output, expected in [('sbp_mmhg','sbp_points',2),
                                          ('bmi_kg_m2','bmi_points',2),
                                          ('tc_mmol_l','cholesterol_points',2 if model==1 else 1)]:
                self.assertEqual(report.calculate(dict(LOW, **{key:LOW[key]+0.01}), model)[output], expected)
        for age, expected in [(47,3),(53,3),(54,4)]:
            self.assertEqual(report.calculate(dict(LOW, age=age),1)['age_points'],expected)

    def test_targets_recompute_printed_low_profile(self):
        # Holding the low profile's immutable fields fixed, user targets return
        # high vascular values to Table 4's printed low categories.
        values = dict(LOW, sbp_mmhg=150, bmi_kg_m2=31, tc_mmol_l=7, active=0)
        targets = 'marker,value,unit\nsbp_mmhg,140,mmHg\nbmi_kg_m2,30,kg/m^2\ntc_mmol_l,6.5,mmol/L\nactive,1,1\n'
        with tempfile.TemporaryDirectory() as tmp:
            p,out = self.run_cli(tmp, values, age='46', targets=targets)
            self.assertEqual(p.returncode,0,p.stderr)
            result=json.loads((out/'levers.json').read_text())
            self.assertEqual(result['targets']['caide_score'],0)
            self.assertAlmostEqual(result['targets']['dementia_20y_pct'],0.13,delta=0.005)
            self.assertEqual(len(result['levers']),4)
        for invalid in ['marker,value,unit\nactive,0.5,1\n',
                        'marker,value,unit\nsbp_mmhg,150,mg/dL\n',
                        'marker,value,unit\nage,46,a\n',
                        'marker,value,unit\nunrecognized,1,1\n']:
            with tempfile.TemporaryDirectory() as tmp:
                p,out=self.run_cli(tmp, targets=invalid)
                self.assertEqual(p.returncode,3,p.stderr)
                self.assertFalse((out/'result.json').exists())


if __name__ == '__main__':
    unittest.main()
