"""Expectations transcribed from Wu et al. 2026, Supplement 1 eTable 3, pp. 38–39.

Written before the implementation. Endpoints and Q labels are printed table cells,
not synthetic predicted mortality examples. Gap tests only check non-extrapolation.
"""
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
    def test_printed_step_ranges(self):
        # eTable 3, 2-minute step test: Male Q1 0–69; Q5 109–190.
        # Female Q1 0–65; Q5 107–190. These are raw-score-to-Q examples.
        for sex, low_top, high_bottom in [('male', 69, 109), ('female', 65, 107)]:
            for value, expected in [(0, 1), (low_top, 1), (high_bottom, 5), (190, 5)]:
                got = report.evaluate(sex, {'step_2min_count': value})
                self.assertEqual(got['step_2min_count_value'], value)
                self.assertEqual(got['step_2min_count_quintile'], expected)

    def test_printed_all_ranges(self):
        # Entire Range columns, in printed Q1, Q2, Q3, Q4, Q5 order.
        expected = {
            'male': {
                'step_2min_count': [(0,69),(70,86),(87,97),(98,108),(109,190)],
                'arm_curl_count': [(0,13),(14,16),(17,19),(20,22),(23,36)],
                'chair_stand_count': [(0,11),(12,13),(14,16),(17,19),(20,33)],
                'back_scratch_cm': [(-50,-25),(-24.5,-15.1),(-15,-7.1),(-7,2),(2.2,30)],
                'chair_reach_cm': [(-30,-7),(-6.9,0),(0.1,3.9),(4,10.6),(10.7,32.3)],
                'one_leg_s': [(0,4.10),(4.12,9.50),(9.56,20.90),(21,29.82),(30,30)],
                'up_go_s': [(8.81,22),(7.20,8.80),(6.20,7.19),(5.30,6.19),(3.70,5.29)],
            },
            'female': {
                'step_2min_count': [(0,65),(66,83),(84,95),(96,106),(107,190)],
                'arm_curl_count': [(0,13),(14,16),(17,18),(19,22),(23,36)],
                'chair_stand_count': [(0,10),(11,13),(14,15),(16,18),(19,33)],
                'back_scratch_cm': [(-50,-14.1),(-14,-5.1),(-5,1),(1.1,4.1),(4.2,30)],
                'chair_reach_cm': [(-30,-0.1),(0,2.9),(3,8),(8.1,15),(15.1,32.3)],
                'one_leg_s': [(0,3.60),(3.61,7.51),(7.58,15.10),(15.12,29.98),(30,30)],
                'up_go_s': [(9.01,22),(7.51,9),(6.51,7.50),(5.71,6.50),(3.70,5.70)],
            },
        }
        for sex, metrics in expected.items():
            for key, rows in metrics.items():
                for quintile, (lo, hi) in enumerate(rows, 1):
                    for value in (lo, hi):
                        with self.subTest(sex=sex, key=key, value=value):
                            got = report.evaluate(sex, {key: value})
                            self.assertEqual(got[key + '_quintile'], quintile)
                            self.assertEqual(got[key + '_range_low'], lo)
                            self.assertEqual(got[key + '_range_high'], hi)

    def run_cli(self, directory, rows, age='72', sex='male', targets=None):
        source = directory / 'measurements.csv'
        source.write_text('marker,value,unit\n' + rows, encoding='utf-8')
        args = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
                '--measurements', str(source), '--out', str(directory / 'out')]
        if age is not None:
            args += ['--age', age]
        if sex is not None:
            args += ['--sex', sex]
        if targets is not None:
            target_file = directory / 'targets.csv'
            target_file.write_text('marker,value,unit\n' + targets, encoding='utf-8')
            args += ['--targets', str(target_file)]
        return subprocess.run(args, text=True, capture_output=True)

    def test_manifest_units_and_normal_result(self):
        manifest = json.loads((ROOT / 'skill.json').read_text())
        specs = {s['key']: s for s in manifest['inputs']}
        self.assertEqual(set(s['key'] for s in manifest['inputs'] if s['from'] == 'measurements'), set(presets.METRICS))
        for key, metric in presets.METRICS.items():
            self.assertEqual(specs[key]['unit'], metric['unit'])
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            p = self.run_cli(d, '30-second arm curl,19,1\n椅坐体前屈,107,mm\n8-foot up-and-go,5.7,s\n', sex='女')
            self.assertEqual(p.returncode, 0, p.stderr)
            output = json.loads((d / 'out/result.json').read_text())['outputs']
            # eTable 3 female: arm curl 19–22 Q4; reach 8.1–15.0 Q4; up-go 3.70–5.70 Q5.
            self.assertEqual(output['arm_curl_count_quintile']['value'], 4)
            self.assertEqual(output['chair_reach_cm_quintile']['value'], 4)
            self.assertEqual(output['up_go_s_quintile']['value'], 5)
            self.assertIsNone(output['one_leg_s_quintile']['value'])
            text = (d / 'out/report.md').read_text()
            self.assertLess(text.index('论文卡片'), text.index('你的结果'))
            self.assertIn('边界', text)
            self.assertIn('不计算综合体能指数', text)

    def test_gaps_and_no_extrapolation(self):
        for sex, key, value in [('male','back_scratch_cm',2.1), ('male','back_scratch_cm',-24.8),
                                ('male','one_leg_s',4.11), ('female','one_leg_s',7.55),
                                ('female','one_leg_s',29.99)]:
            got = report.evaluate(sex, {key: value})
            self.assertIsNone(got[key + '_quintile'])
            self.assertEqual(got[key + '_status'], 'table_gap')
        got = report.evaluate('male', {'step_2min_count': 191, 'up_go_s': 3.5})
        self.assertEqual(got['step_2min_count_status'], 'outside_table')
        self.assertIsNone(got['up_go_s_quintile'])
        # Preserve the supplied fractional stance value: do not round it into Q5.
        got = report.evaluate('female', {'one_leg_s': 29.98})
        self.assertEqual(got['one_leg_s_quintile'], 4)

    def test_bad_inputs_and_stale_results(self):
        cases = [('up_go_s,5,kg\n','72','male'), ('up_go_s,9999,s\n','72','male'),
                 ('chair_stand_count,2.5,1\n','72','male'), ('one_leg_s,31,s\n','72','male'),
                 ('arm_curl_count,NaN,1\n','72','male'), ('','72','male'),
                 ('arm_curl_count,19,1\n',None,'male'), ('arm_curl_count,19,1\n','64','male'),
                 ('arm_curl_count,19,1\n','91','male'), ('arm_curl_count,19,1\n','abc','male'),
                 ('arm_curl_count,19,1\n','72',None), ('arm_curl_count,19,1\n','72','unknown'),
                 ('8-foot up-and-go,5,\n','72','male'), ('unknown,19,1\n','72','male'),
                 ('arm_curl_count,19,1\narm_curl_count,20,1\n','72','male')]
        for rows, age, sex in cases:
            with self.subTest(rows=rows, age=age, sex=sex), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                self.assertEqual(self.run_cli(d, 'arm_curl_count,19,1\n').returncode, 0)
                p = self.run_cli(d, rows, age, sex)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertTrue((d / 'out/problems.json').exists())
                self.assertFalse((d / 'out/result.json').exists())
                self.assertFalse((d / 'out/levers.json').exists())
                text = (d / 'out/report.md').read_text()
                self.assertIn('论文卡片', text)
                self.assertNotIn('你的结果', text)

    def test_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            p = self.run_cli(d, 'arm_curl_count,19,1\n', targets='arm_curl_count,20,1\n')
            self.assertEqual(p.returncode, 0, p.stderr)
            levers = json.loads((d / 'out/levers.json').read_text())
            # eTable 3 male arm curl: 17–19 Q3, 20–22 Q4.
            self.assertEqual(levers['current']['arm_curl_count_quintile'], 3)
            self.assertEqual(levers['targets']['outputs']['arm_curl_count_quintile'], 4)
            self.assertEqual(levers['levers'][0]['outputs']['arm_curl_count_quintile'], 4)
            p = self.run_cli(d, 'arm_curl_count,19,1\n', targets='one_leg_s,30,s\n')
            self.assertEqual(p.returncode, 3)
            self.assertFalse((d / 'out/result.json').exists())
            p = self.run_cli(d, 'arm_curl_count,19,1\n', targets='arm_curl_count,20,kg\n')
            self.assertEqual(p.returncode, 3)


if __name__ == '__main__':
    unittest.main()
