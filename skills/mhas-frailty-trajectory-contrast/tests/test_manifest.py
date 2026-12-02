"""Expected outputs are printed in Results and Supplementary Table S6 (MI).

Results: female–male gap 0.016 at 2 years and 0.029 at 17 years.
Tolerance 0.0005 is half the last printed decimal place, not a fitted constant.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from personal_report import contrast, levers
from presets import CATEGORIES, INPUT_UNITS


def profile(time=0):
    return dict(age=60, sex=2, reference_age_years=60, time_years=time,
                education=1, rural=0, vigorous_activity=0, smoking=0,
                self_rated_health=1, drinking=0, insurance=0, cognition=1)


class ManifestTests(unittest.TestCase):
    def test_printed_s6_term_contrasts(self):
        base = profile()
        base["sex"] = 1
        cases = [("age", 61, 0.00131), ("education", 2, -0.01178),
                 ("education", 3, -0.01474), ("rural", 1, 0.00667),
                 ("vigorous_activity", 1, -0.00500), ("smoking", 1, 0.00767),
                 ("smoking", 2, -0.00807), ("self_rated_health", 2, 0.02521),
                 ("self_rated_health", 3, 0.04126), ("self_rated_health", 4, 0.10004),
                 ("self_rated_health", 5, 0.16982), ("drinking", 1, -0.00540),
                 ("insurance", 1, 0.00095), ("cognition", 2, 0.13899),
                 ("cognition", 3, 0.00198), ("cognition", 4, 0.14903)]
        for key, value, expected in cases:
            with self.subTest(key=key, value=value):
                self.assertAlmostEqual(contrast(dict(base, **{key: value})), expected, places=10)

    def test_printed_s6_time_interactions(self):
        # Difference of slopes cancels all other terms. Expected interactions
        # are the printed S6 MI coefficients, not generated predictions.
        base = dict(profile(), sex=1)
        for key, level, coefficient in [("sex", 2, 0.00087),
                                        ("age", 61, 0.00029),
                                        ("drinking", 1, -0.00072),
                                        ("cognition", 2, -0.00571),
                                        ("cognition", 3, 0.00022),
                                        ("cognition", 4, -0.00327)]:
            changed = dict(base, **{key: level})
            slope_difference = (contrast(dict(changed, time_years=1)) - contrast(changed)
                                - contrast(dict(base, time_years=1)) + contrast(base))
            self.assertAlmostEqual(slope_difference, coefficient, places=10)

    def run_cli(self, folder, rows=None, age="60", sex="female", targets=None):
        folder = Path(folder)
        data = profile(2)
        data.pop("age")
        data.pop("sex")
        if rows is None:
            rows = [f"{k},{v},{INPUT_UNITS[k]}" for k, v in data.items()]
        source = folder / "input.csv"
        source.write_text("marker,value,unit\n" + "\n".join(rows), encoding="utf-8")
        cmd = [sys.executable, str(ROOT / "scripts/personal_report.py"),
               "--measurements", str(source), "--out", str(folder / "out")]
        if age is not None:
            cmd += ["--age", age]
        if sex is not None:
            cmd += ["--sex", sex]
        if targets is not None:
            target = folder / "targets.csv"
            target.write_text("marker,value,unit\n" + targets, encoding="utf-8")
            cmd += ["--targets", str(target)]
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_manifest_keys_and_units(self):
        manifest = json.loads((ROOT / "skill.json").read_text())
        self.assertEqual({s["key"]: s["unit"] for s in manifest["inputs"]}, INPUT_UNITS)
        self.assertEqual(manifest["validation"]["status"], "draft")
        self.assertTrue(manifest["validation"]["gap_zh"].startswith("预印本，未经同行评审"))

    def test_result_matches_printed_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli(tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            out = Path(tmp) / "out"
            value = json.loads((out / "result.json").read_text())["outputs"]["fi_contrast"]["value"]
            self.assertAlmostEqual(value, 0.016, delta=0.0005)
            report = (out / "report.md").read_text()
            self.assertLess(report.index("论文卡片"), report.index("你的模型差值"))
            self.assertIn("边界", report)
            self.assertTrue((out / "levers.json").exists())

    def test_invalid_inputs_clear_previous_outputs(self):
        data = profile(2)
        data.pop("age")
        data.pop("sex")
        good = [f"{k},{v},{INPUT_UNITS[k]}" for k, v in data.items()]
        cases = [([r.replace("time_years,2,a", "time_years,2,mg/L") for r in good], {}),
                 ([r.replace("time_years,2,a", "time_years,18,a") for r in good], {}),
                 ([r for r in good if not r.startswith("cognition,")], {}),
                 ([r.replace("cognition,1,1", "cognition,1.5,1") for r in good], {}),
                 (good, {"age": "abc"}), (good, {"age": "nan"}),
                 (good, {"sex": "unknown"}), (good, {"age": None}),
                 (good, {"targets": "unknown,1,1"}),
                 (good, {"targets": "time_years,3,a"})]
        for rows, kwargs in cases:
            with self.subTest(kwargs=kwargs, rows=rows), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(self.run_cli(tmp).returncode, 0)
                result = self.run_cli(tmp, rows=rows, **kwargs)
                self.assertEqual(result.returncode, 3, result.stderr)
                out = Path(tmp) / "out"
                self.assertTrue((out / "problems.json").exists())
                self.assertFalse((out / "result.json").exists())
                self.assertFalse((out / "levers.json").exists())
                self.assertNotIn("你的模型差值", (out / "report.md").read_text())

    def test_targets_and_discrete_sensitivity(self):
        values = profile()
        result = levers(values, {"vigorous_activity": 1})
        self.assertAlmostEqual(result["targets"]["fi_contrast_delta"], -0.00500, places=10)
        self.assertAlmostEqual(result["levers"][0]["fi_contrast_delta"], -0.00500, places=10)
        self.assertEqual(len(result["sensitivity"]), len(INPUT_UNITS))
        for row in result["sensitivity"]:
            if row["key"] in CATEGORIES:
                self.assertIn("alternatives", row)

    def test_cli_target_and_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli(tmp, targets="vigact,1,1")
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((Path(tmp) / "out/levers.json").read_text())
            self.assertAlmostEqual(data["targets"]["fi_contrast_delta"], -0.00500, places=10)


def test_printed_sex_contrasts():
    # Printed inputs: female minus male, at 2 / 17 years. Common age,
    # wealth and all non-sex covariates cancel algebraically. The synthetic
    # shared profile here is only a vehicle for that exact cancellation.
    for time, expected in [(2, 0.016), (17, 0.029)]:
        female = dict(profile(time), education=3, cognition=3, self_rated_health=4)
        male = dict(female, sex=1)
        assert abs(contrast(female) - contrast(male) - expected) <= 0.0005


if __name__ == "__main__":
    unittest.main()
