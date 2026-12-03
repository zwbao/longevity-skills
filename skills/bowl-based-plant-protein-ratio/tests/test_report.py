"""Additional synthetic arithmetic and report checks; no paper reproduction."""
import json
from pathlib import Path
import tempfile
import unittest

from test_manifest import run_report


class ReportTests(unittest.TestCase):
    def test_unequal_volumes_and_single_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for plant, animal in ((2, 5), (5, 2), (0, 2), (2, 0)):
                with self.subTest(plant=plant, animal=animal):
                    proc = run_report(folder, f"plant_food_bowl_equivalents,{plant},1\nanimal_food_bowl_equivalents,{animal},1\n")
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    ratio = json.loads((folder / "out/result.json").read_text())["outputs"]["plant_food_volume_ratio"]["value"]
                    # Conservation identity, with original synthetic inputs as
                    # the oracle; no fabricated paper output or fitted constant.
                    self.assertAlmostEqual(ratio * (plant + animal), plant)
                    self.assertGreaterEqual(ratio, 0)
                    self.assertLessEqual(ratio, 1)

    def test_outside_age_warning_and_recovery_removes_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            proc = run_report(folder, "plant_food_bowl_equivalents,1,1\n")
            self.assertEqual(proc.returncode, 3)
            proc = run_report(folder, "plant_food_bowl_equivalents,1,1\nanimal_food_bowl_equivalents,2,1\n", "--age", "40", "--sex", "unknown")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse((folder / "out/problems.json").exists())
            self.assertIn("不能直接外推", (folder / "out/report.md").read_text())


if __name__ == "__main__":
    unittest.main()
