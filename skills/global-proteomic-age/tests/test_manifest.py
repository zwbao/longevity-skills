"""Interface and algebraic checks only; no published individual example exists.

Fixtures below are synthetic. Expected behavior is the printed equal-weight
definition (Methods, Proteomic age calculation; author R code lines 1561–1565),
not numeric predictions obtained by running this implementation. These tests
do not qualify as reproduction; validation remains draft.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from presets import CLOCKS, INPUT_UNITS, N_CLOCKS


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / 'skill.json').read_text())

    def cli(self, folder, rows=None, targets=None, extra=()):
        if rows is None:
            rows = [(key, 50 + index, 'a') for index, key in enumerate(CLOCKS)]
        path = folder / 'measurements.csv'
        path.write_text('marker,value,unit\n' + ''.join(f'{k},{v},{u}\n' for k, v, u in rows))
        cmd = [sys.executable, str(ROOT / 'scripts/personal_report.py'),
               '--measurements', str(path), '--out', str(folder / 'out'), *extra]
        if targets is not None:
            target_path = folder / 'targets.csv'
            target_path.write_text(targets)
            cmd += ['--targets', str(target_path)]
        return subprocess.run(cmd, capture_output=True, text=True)

    def result(self, folder):
        return json.loads((folder / 'out/result.json').read_text())['outputs']['global_age_years']['value']

    def test_manifest_matches_presets(self):
        self.assertEqual({x['key']: x.get('unit', '') for x in self.manifest['inputs']}, INPUT_UNITS)
        self.assertEqual(len(CLOCKS), 5)  # Printed denominator /5 in author code.
        self.assertEqual(N_CLOCKS, 5)
        self.assertEqual(self.manifest['validation']['status'], 'draft')
        self.assertEqual(self.manifest['inputs_status'], 'draft')

    def test_cli_equal_weight_definition_and_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rows = [(key, 50 + index, 'a') for index, key in enumerate(CLOCKS)]
            run = self.cli(folder, rows)
            self.assertEqual(run.returncode, 0, run.stderr)
            # Conservation identity, not an invented paper prediction.
            self.assertAlmostEqual(self.result(folder) * 5, sum(v for _, v, _ in rows))
            text = (folder / 'out/report.md').read_text()
            self.assertLess(text.index('论文卡片'), text.index('你的结果'))
            self.assertIn('边界：', text)
            self.assertIn('仍在验证', text)
            self.assertIn('LOWESS', text)
            self.assertEqual(set(json.loads((folder / 'out/result.json').read_text())['outputs']),
                             {'global_age_years'})

    def test_identical_inputs_preserve_input_and_units(self):
        # Identity of an arithmetic mean; 51.4 is not claimed as a patient example.
        value = 51.4
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rows = [(self.manifest['inputs'][i]['aliases'][0], value * 12, 'mo')
                    for i in range(N_CLOCKS)]
            run = self.cli(folder, rows)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertAlmostEqual(self.result(folder), value)

    def test_invalid_inputs_remove_stale_results(self):
        base = [(key, 50 + i, 'a') for i, key in enumerate(CLOCKS)]
        cases = [base[:-1], [], [(base[0][0], 50, 'mg/L'), *base[1:]],
                 [(base[0][0], 500, 'a'), *base[1:]],
                 [(base[0][0], 'nan', 'a'), *base[1:]],
                 [(base[0][0], 'oops', 'a'), *base[1:]],
                 [('Oh organismal age', 50, 'a'), *base[1:]],
                 [*base, (base[0][0], 80, 'a')],
                 [(self.manifest['inputs'][0]['aliases'][0], 50, ''), *base[1:]]]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for rows in cases:
                with self.subTest(rows=rows):
                    self.assertEqual(self.cli(folder).returncode, 0)
                    run = self.cli(folder, rows)
                    self.assertEqual(run.returncode, 3, run.stderr)
                    self.assertTrue(json.loads((folder / 'out/problems.json').read_text())['problems'])
                    self.assertFalse((folder / 'out/result.json').exists())
                    self.assertFalse((folder / 'out/levers.json').exists())
                    text = (folder / 'out/report.md').read_text()
                    self.assertIn('论文卡片', text)
                    self.assertIn('边界', text)
                    self.assertNotIn('你的结果', text)
            self.assertEqual(self.cli(folder).returncode, 0)
            self.assertFalse((folder / 'out/problems.json').exists())

    def test_targets_obey_printed_linear_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            targets = f'marker,value,unit\n{CLOCKS[0]},45,a\n{CLOCKS[1]},48,a\n'
            run = self.cli(folder, targets=targets)
            self.assertEqual(run.returncode, 0, run.stderr)
            scenarios = json.loads((folder / 'out/levers.json').read_text())
            for sensitivity in scenarios['sensitivity']:
                self.assertEqual(sensitivity['years_per_unit'] * 5, 1)
            for lever in scenarios['levers']:
                self.assertAlmostEqual(lever['global_age_delta'] * 5, lever['to'] - lever['from'])
            self.assertAlmostEqual(scenarios['targets']['global_age_delta'],
                                   sum(x['global_age_delta'] for x in scenarios['levers']))
            self.assertIn('不是干预效果', scenarios['note_zh'])

    def test_bad_targets_and_context_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for target in ['marker,value,unit\n', 'marker,value,unit\nunknown,50,a\n',
                           f'marker,value,unit\n{CLOCKS[0]},50,mg/L\n',
                           f'marker,value,unit\n{CLOCKS[0]},500,a\n']:
                self.assertEqual(self.cli(folder, targets=target).returncode, 3)
            for extra in [('--age', 'oops'), ('--age', 'nan'), ('--age', '200'), ('--sex', 'unknown')]:
                self.assertEqual(self.cli(folder, extra=extra).returncode, 3)

    def test_context_does_not_change_age(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(self.cli(folder).returncode, 0)
            baseline = self.result(folder)
            self.assertEqual(self.cli(folder, extra=('--age', '80', '--sex', '女')).returncode, 0)
            self.assertEqual(self.result(folder), baseline)
            self.assertIn('超出', (folder / 'out/report.md').read_text())

    def test_missing_file_and_malformed_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for args in [[], ['--measurements', str(folder / 'absent.csv')]]:
                run = subprocess.run([sys.executable, str(ROOT / 'scripts/personal_report.py'),
                                      '--out', str(folder / 'out'), *args], capture_output=True)
                self.assertEqual(run.returncode, 3)
            self.assertEqual(self.cli(folder, targets='marker,value,unit\nx,1,a,extra\n').returncode, 3)


if __name__ == '__main__':
    unittest.main()
