"""Draft validation: Table S7 verifies the released artifact, not a personal example.

Printed Table S7 cells: SaltyFoods 6.96 72.04 92.11 97.03 118.49;
WholeGrains 67.61 63.42 8.78 80.70 111.66.
No printed individual questionnaire/prediction pair exists in the sources reviewed.
CLI tests compare with the loaded artifact; they are not paper-example assertions.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import presets
from forest import load_model


class TestManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = load_model()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.manifest = json.loads((ROOT / "skill.json").read_text())
        self.values = {k: int(i % 2 == 0) for i, k in enumerate(presets.FEATURES)}

    def run_report(self, rows=None, extra=()):
        path = self.base / "input.csv"
        path.write_text("marker,value,unit\n" + (rows if rows is not None else
                        "".join(f"{k},{v},1\n" for k, v in self.values.items())))
        out = self.base / "out"
        proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                               "--measurements", str(path), "--out", str(out), *extra],
                              text=True, capture_output=True)
        return proc, out, (out / "report.md").read_text()

    def test_table_s7_artifact_importance_not_personal_validation(self):
        # MDA = stored permutation mean / stored standard error, as randomForest importance().
        for feature, expected in [
            ("SaltyFoods", [6.96, 72.04, 92.11, 97.03, 118.49]),
            ("WholeGrains", [67.61, 63.42, 8.78, 80.70, 111.66]),
        ]:
            actuals = self.model.importance(feature)
            if feature == "SaltyFoods":
                # This printed cell does NOT agree at two-decimal rounding precision.
                # Record that gap explicitly instead of changing the model or widening tolerance.
                self.assertNotAlmostEqual(actuals[0], 6.96, delta=0.0051)
                actuals, expected = actuals[1:], expected[1:]
            for actual, printed in zip(actuals, expected):
                self.assertAlmostEqual(actual, printed, delta=0.0051)

    def test_manifest_and_model_encoding(self):
        specs = {x["key"]: x for x in self.manifest["inputs"] if x["from"] == "measurements"}
        self.assertEqual(list(specs), list(presets.FEATURES))
        self.assertEqual(self.model.features, list(presets.FEATURES.values()))
        for key, spec in specs.items():
            self.assertEqual(spec["unit"], "1")
            self.assertEqual(spec["range"], [0, 1])
            self.assertEqual(self.model.levels[presets.FEATURES[key]], ["y", "n"])
        self.assertEqual(self.manifest["validation"]["status"], "draft")

    def test_normal_report_and_targets_use_artifact(self):
        target = self.base / "target.csv"
        key = next(iter(self.values))
        target.write_text(f"marker,value,unit\n{key},{1-self.values[key]},1\n")
        proc, out, report = self.run_report(extra=("--targets", str(target)))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        outputs = json.loads((out / "result.json").read_text())["outputs"]
        expected = self.model.predict(self.values)
        for key, value in expected.items():
            self.assertEqual(outputs[key]["value"], value)
        self.assertAlmostEqual(sum(outputs[f"dp{i}_vote_fraction"]["value"] for i in (1, 2, 3)), 1)
        changes = json.loads((out / "levers.json").read_text())
        self.assertEqual(len(changes["sensitivity"]), len(presets.FEATURES))
        key = next(iter(self.values))
        changed = {**self.values, key: 1-self.values[key]}
        self.assertEqual(changes["targets"]["outputs"], self.model.predict(changed))
        self.assertEqual(changes["levers"][0]["outputs"], changes["targets"]["outputs"])
        self.assertLess(report.index("## 论文卡片"), report.index("## 你的结果"))
        self.assertIn(presets.BOUNDARY, report)
        self.assertIn("仍在验证", report)

    def test_aliases_and_optional_profile_do_not_change_prediction(self):
        rows = "".join(f"{presets.FEATURES[k]},{v},1\n" for k,v in self.values.items())
        proc, out, _ = self.run_report(rows, ("--age", "70", "--sex", "female"))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        outputs = json.loads((out / "result.json").read_text())["outputs"]
        self.assertEqual(outputs["dietary_pattern"]["value"], self.model.predict(self.values)["dietary_pattern"])

    def test_bad_inputs_stop_and_clear_stale_outputs(self):
        valid = "".join(f"{k},{v},1\n" for k,v in self.values.items())
        key = next(iter(self.values))
        first = f"{key},{self.values[key]},1\n"
        cases = [valid.replace(first, f"{key},1,mg/L\n"),
                 valid.replace(first, f"{key},2,1\n"),
                 valid.replace(first, f"{key},0.5,1\n"),
                 valid.replace(first, ""), valid.replace(first, f"{key},nan,1\n"),
                 valid + "unrecognized_item,1,1\n", valid + f"{key},0,1\n"]
        proc, out, _ = self.run_report()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for rows in cases:
            proc, out, report = self.run_report(rows)
            self.assertEqual(proc.returncode, 3, proc.stderr)
            self.assertTrue(json.loads((out / "problems.json").read_text())["problems"])
            self.assertFalse((out / "result.json").exists())
            self.assertFalse((out / "levers.json").exists())
            self.assertNotIn("## 你的结果", report)
            self.assertIn("## 论文卡片", report)


if __name__ == "__main__":
    unittest.main()
