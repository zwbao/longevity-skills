"""Section 2.6 prints cutoffs, not a personal worked example: validation=draft.

The two printed constants are 34.2 milli-gravity for osteoporosis and
38.8 milli-gravity for sarcopenia. Remaining fixtures test software only.
"""
import json
from pathlib import Path
import subprocess
import sys
import unittest
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets


class TestManifest(unittest.TestCase):
    def test_printed_constants(self):
        self.assertEqual(presets.CUTOFFS_MILLIGRAVITY,
                         {"osteoporosis": 34.2, "sarcopenia": 38.8})

    def test_manifest_contract(self):
        manifest = json.loads((ROOT / "skill.json").read_text())
        spec = manifest["inputs"][0]
        self.assertEqual(spec["key"], presets.INPUT_KEY)
        self.assertEqual(spec["unit"], presets.INPUT_UNIT)
        self.assertEqual(spec["range"], list(presets.INPUT_RANGE))
        self.assertEqual(manifest["validation"]["status"], "draft")

    def run_report(self, folder, rows, targets=None, protocol="paper-comparable"):
        path = folder / "measurements.csv"
        path.write_text("marker,value,unit\n" + rows)
        out = folder / "out"
        args = [sys.executable, str(ROOT / "scripts/personal_report.py"),
                "--measurements", str(path), "--out", str(out)]
        if protocol is not None:
            args += ["--protocol", protocol]
        if targets is not None:
            target = folder / "targets.csv"
            target.write_text("marker,value,unit\n" + targets)
            args += ["--targets", str(target)]
        proc = subprocess.run(args, text=True, capture_output=True)
        values = {k: v["value"] for k, v in
                  json.loads((out / "result.json").read_text())["outputs"].items()}
        return proc, out, values

    def test_normal_result_and_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, out, values = self.run_report(Path(tmp),
                "activity_gravity_ratio,0.035,1\n",
                "activity_gravity_ratio,0.04,1\n")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(values["osteoporosis_position"], "above")
            self.assertEqual(values["sarcopenia_position"], "below")
            self.assertAlmostEqual(values["activity_milligravity"], 35)
            self.assertAlmostEqual(values["osteoporosis_difference_milligravity"], 0.8)
            scenario = json.loads((out / "levers.json").read_text())
            self.assertEqual(scenario["targets"]["outputs"]["sarcopenia_position"], "above")
            report = (out / "report.md").read_text()
            self.assertLess(report.index("## 论文卡片"), report.index("## 你的数值比较"))
            self.assertIn("仍在验证", report)
            self.assertIn("边界: " + presets.BOUNDARY, report)

    def test_units_and_exact_cutoff_display(self):
        for row in ["activity_gravity_ratio,0.0342,1\n",
                    "整体活动加速度与重力加速度之比,3.42,%\n"]:
            with self.subTest(row=row), tempfile.TemporaryDirectory() as tmp:
                proc, _, values = self.run_report(Path(tmp), row)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(values["osteoporosis_position"], "at_printed_cutoff")
                self.assertEqual(values["sarcopenia_position"], "below")

    def test_invalid_inputs_and_stale_outputs(self):
        invalid = ["activity_gravity_ratio,35,mg\n", "activity_gravity_ratio,0.03,mg\n",
                   "activity_gravity_ratio,0.03,g\n", "activity_gravity_ratio,0.03,\n",
                   "activity_gravity_ratio,35,1\n", "activity_gravity_ratio,-0.01,1\n",
                   "activity_gravity_ratio,nan,1\n", "activity_gravity_ratio,abc,1\n", "",
                   "activity_gravity_ratio,0.03,1\nactivity_gravity_ratio,0.04,1\n"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for row in invalid:
                with self.subTest(row=row):
                    self.run_report(folder, "activity_gravity_ratio,0.035,1\n")
                    proc, out, values = self.run_report(folder, row)
                    self.assertEqual(proc.returncode, 3, proc.stderr)
                    self.assertTrue(json.loads((out / "problems.json").read_text())["problems"])
                    self.assertTrue(all(v is None for v in values.values()))
                    self.assertFalse((out / "levers.json").exists())
                    report = (out / "report.md").read_text()
                    self.assertIn("## 论文卡片", report)
                    self.assertNotIn("## 你的数值比较", report)
                    self.assertIn("边界: " + presets.BOUNDARY, report)

    def test_protocol_and_invalid_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for protocol in [None, "smartwatch"]:
                proc, _, _ = self.run_report(folder, "activity_gravity_ratio,0.035,1\n", protocol=protocol)
                self.assertEqual(proc.returncode, 3)
            for target in ["activity_gravity_ratio,40,mg\n", "age,65,a\n", ""]:
                proc, out, _ = self.run_report(folder, "activity_gravity_ratio,0.035,1\n", targets=target)
                self.assertEqual(proc.returncode, 3)
                self.assertFalse((out / "levers.json").exists())


if __name__ == "__main__":
    unittest.main()
