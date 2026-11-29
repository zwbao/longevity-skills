"""Expectations transcribed from Rafiq et al., npj Aging 2026, Tables 2–3."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


class ManifestTests(unittest.TestCase):
    def test_printed_bmi_iqr_example(self):
        # Table 3: BMI | Q25 24.3 | Q75 30.4 | IQR 6.1 |
        # 16th beta −0.0038 | beta_IQR −0.0233.
        # Four-decimal beta rounding contributes <= 6.1 * 0.00005;
        # printed beta_IQR contributes <= 0.00005; total < 0.00036 m/s.
        got = report.contrast("bmi", 16, 30.4, 24.3)
        self.assertAlmostEqual(got["association_difference_m_s"], -0.0233, delta=0.00036)

    def test_printed_grip_iqr_example(self):
        # Table 3: Average grip strength (kg) | 25.3 | 42.4 | 17.1 |
        # 16th beta 0.0011 | beta_IQR 0.0182.
        # Absolute tolerance: 17.1 * 0.00005 + 0.00005 < 0.00091 m/s.
        got = report.contrast("grip", 16, 42.4, 25.3)
        self.assertAlmostEqual(got["association_difference_m_s"], 0.0182, delta=0.00091)

    def run_cli(self, directory, rows="BMI,30.4,kg/m^2\n", targets=None,
                predictor="bmi", quantile="16", age="65", independent="1"):
        source = directory / "measurements.csv"
        source.write_text("marker,value,unit\n" + rows, encoding="utf-8")
        cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
               "--measurements", str(source), "--out", str(directory / "out"),
               "--predictor", predictor, "--quantile", quantile]
        if age is not None:
            cmd += ["--age", age]
        if independent is not None:
            cmd += ["--independent", independent]
        if targets is not None:
            path = directory / "targets.csv"
            path.write_text("marker,value,unit\n" + targets, encoding="utf-8")
            cmd += ["--targets", str(path)]
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_manifest_and_printed_cli_result(self):
        manifest = json.loads((ROOT / "skill.json").read_text())
        specs = {s["key"]: s for s in manifest["inputs"]}
        for spec in presets.PREDICTORS.values():
            self.assertEqual(specs[spec["key"]]["unit"], spec["unit"])
            self.assertEqual(specs[spec["key"]]["range"], spec["range"])
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            p = self.run_cli(d)
            self.assertEqual(p.returncode, 0, p.stderr)
            result = json.loads((d / "out/result.json").read_text())["outputs"]
            self.assertAlmostEqual(result["association_difference_m_s"]["value"],
                                   -0.0233, delta=0.00036)
            text = (d / "out/report.md").read_text()
            self.assertLess(text.index("论文卡片"), text.index("你的关联对比"))
            self.assertIn("边界", text)
            self.assertIn("表 2", text)
            self.assertIn("表 3", text)

    def test_table2_unit_contrasts_and_ci_reversal(self):
        # Table 2 printed per-unit estimates and endpoints, not computed fixtures.
        cases = [
            ("bmi", 16, 25.3, 24.3, (-0.0038, -0.0045, -0.0031)),
            ("bmi", 50, 25.3, 24.3, (-0.0039, -0.0045, -0.0033)),
            ("bmi", 78, 25.3, 24.3, (-0.0044, -0.0051, -0.0037)),
            ("grip", 16, 26.3, 25.3, (0.0011, 0.0006, 0.0016)),
        ]
        keys = ("association_difference_m_s", "coefficient_ci_low_m_s", "coefficient_ci_high_m_s")
        for predictor, quantile, current, ref, printed in cases:
            got = report.contrast(predictor, quantile, current, ref)
            for key, expected in zip(keys, printed):
                self.assertAlmostEqual(got[key], expected)
            reverse = report.contrast(predictor, quantile, ref, current)
            self.assertAlmostEqual(reverse[keys[0]], -got[keys[0]])
            self.assertAlmostEqual(reverse[keys[1]], -got[keys[2]])
            self.assertAlmostEqual(reverse[keys[2]], -got[keys[1]])

    def test_targets_and_exact_pound_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            p = self.run_cli(d, rows="BMI,24.3,kg/m^2\n", targets="BMI,30.4,kg/m^2\n")
            self.assertEqual(p.returncode, 0, p.stderr)
            levers = json.loads((d / "out/levers.json").read_text())
            self.assertEqual(levers["schema"], "longevity-levers/1")
            self.assertAlmostEqual(levers["targets"]["outputs"]["association_difference_m_s"],
                                   -0.0233, delta=0.00036)
            self.assertAlmostEqual(levers["levers"][0]["change"]["association_difference_m_s"],
                                   -0.0233, delta=0.00036)
            self.assertEqual(levers["sensitivity"][0]["gait_m_s_per_unit"], -0.0038)
            # Same published grip example, represented in lb via the exact unit definition.
            p = self.run_cli(d, rows=f"average grip strength,{42.4 / 0.45359237},lb\n", predictor="grip")
            self.assertEqual(p.returncode, 0, p.stderr)
            result = json.loads((d / "out/result.json").read_text())["outputs"]
            self.assertAlmostEqual(result["association_difference_m_s"]["value"], 0.0182, delta=0.00091)

    def test_invalid_inputs_exit3_and_clear_stale_outputs(self):
        cases = [
            {"rows": "BMI,30.4,kg\n"},
            {"rows": "BMI,300,kg/m^2\n"},
            {"rows": "BMI,nan,kg/m^2\n"},
            {"rows": "BMI,30.4,\n"},
            {"rows": ""},
            {"rows": "unknown,30.4,kg/m^2\n"},
            {"rows": "BMI,24.3,kg/m^2\nBMI,30.4,kg/m^2\n"},
            {"rows": "grip_kg,42.4,kg\n"},
            {"rows": "BMI,24.3,kg/m^2\ngrip_kg,42.4,kg\n"},
            {"age": None}, {"age": "44"}, {"age": "86"}, {"age": "bad"},
            {"independent": None}, {"independent": "0"}, {"independent": "0.5"},
            {"predictor": "unknown"}, {"quantile": "50.5"}, {"quantile": "90"},
            {"predictor": "grip", "quantile": "78", "rows": "grip_kg,42.4,kg\n"},
            {"targets": ""}, {"targets": "grip_kg,42.4,kg\n"},
            {"targets": "BMI,30.4,m\n"}, {"targets": "BMI,300,kg/m^2\n"},
        ]
        for args in cases:
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                self.assertEqual(self.run_cli(d).returncode, 0)
                p = self.run_cli(d, **args)
                self.assertEqual(p.returncode, 3, p.stderr)
                self.assertTrue((d / "out/problems.json").exists())
                self.assertFalse((d / "out/result.json").exists())
                self.assertFalse((d / "out/levers.json").exists())
                text = (d / "out/report.md").read_text()
                self.assertIn("论文卡片", text)
                self.assertNotIn("你的关联对比", text)


if __name__ == "__main__":
    unittest.main()
