"""Synthetic interface/arithmetic checks, NOT a reproduced paper example.

Methods/Lifestyle defines a bowl-volume ratio, but Table 1 prints only group
summaries; Tables 2–3, Figures 1–2 and ESM Tables S1–S6 print no paired personal
bowl inputs and ratio output. Validation must remain draft.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "skill.json").read_text())


def run_report(folder, rows, *extra):
    path = folder / "intake.csv"
    path.write_text("marker,value,unit\n" + rows, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/personal_report.py"),
         "--measurements", str(path), "--out", str(folder / "out"), *extra],
        text=True, capture_output=True,
    )


class ManifestTests(unittest.TestCase):
    def test_manifest_matches_presets(self):
        spec = importlib.util.spec_from_file_location("ratio_presets", ROOT / "scripts/presets.py")
        presets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(presets)
        for item in MANIFEST["inputs"]:
            if item["from"] == "measurements":
                self.assertEqual(item["unit"], presets.INPUT_UNITS[item["key"]])
                self.assertEqual(item["range"], list(presets.BOWL_RANGE))
        self.assertEqual(MANIFEST["validation"]["status"], "draft")

    def test_normal_result_and_common_bowl_scale_invariance(self):
        # Invented software fixtures, not people or paper examples. Equal food
        # volumes must split the total equally; a common scale cancels out.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            results = []
            for volume in (1, 3):
                proc = run_report(folder, f"植物蛋白食物碗当量,{volume},1\n动物蛋白食物碗当量,{volume},1\n", "--age", "68")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                result = json.loads((folder / "out/result.json").read_text())["outputs"]
                ratio = result["plant_food_volume_ratio"]["value"]
                self.assertAlmostEqual(ratio + ratio, 1)
                self.assertAlmostEqual(result["plant_food_volume_pct"]["value"], ratio * 100)
                results.append(ratio)
            self.assertEqual(*results)
            report = (folder / "out/report.md").read_text()
            self.assertLess(report.index("论文卡片"), report.index("你的膳食记录"))
            self.assertIn("边界:", report)
            self.assertIn("不是蛋白质克数占比", report)
            self.assertIn("不是个人摄入目标", report)

    def test_wrong_missing_and_out_of_range_inputs_exit_three(self):
        cases = [
            "plant_food_bowl_equivalents,1,g\nanimal_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,-1,1\nanimal_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,101,1\nanimal_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,0,1\nanimal_food_bowl_equivalents,0,1\n",
            "plant_food_bowl_equivalents,NaN,1\nanimal_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,text,1\nanimal_food_bowl_equivalents,1,1\n",
            "plant_food_bowl_equivalents,1,1\nanimal_food_bowl_equivalents,1,1\nplant_food_bowl_equivalents,2,1\n",
        ]
        for rows in cases:
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                # A failed rerun must not leave yesterday's successful result.
                good = run_report(folder, "plant_food_bowl_equivalents,1,1\nanimal_food_bowl_equivalents,1,1\n")
                self.assertEqual(good.returncode, 0, good.stderr)
                proc = run_report(folder, rows)
                self.assertEqual(proc.returncode, 3, proc.stderr)
                self.assertTrue(json.loads((folder / "out/problems.json").read_text())["problems"])
                self.assertFalse((folder / "out/result.json").exists())
                report = (folder / "out/report.md").read_text()
                self.assertNotIn("你的膳食记录", report)
                self.assertIn("论文卡片", report)
                self.assertIn("边界:", report)

    def test_age_parse_and_missing_file_are_input_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rows = "plant_food_bowl_equivalents,1,1\nanimal_food_bowl_equivalents,1,1\n"
            for age in ("nonsense", "nan", "200"):
                proc = run_report(folder, rows, "--age", age)
                self.assertEqual(proc.returncode, 3, proc.stderr)
            proc = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"),
                                   "--measurements", str(folder / "absent.csv"),
                                   "--out", str(folder / "out")], capture_output=True)
            self.assertEqual(proc.returncode, 3)


if __name__ == "__main__":
    unittest.main()
