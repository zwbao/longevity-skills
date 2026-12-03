"""Engineering checks, NOT a reproduction of the published model's accuracy.

No per-person volume with a matching released prediction was found in the paper.
The label assertions below come from Inference.py (CSF, GM, WM in that order).
Synthetic arrays test conservation, units, and failure handling; they must never
be promoted to a printed clinical example in skill.json.
"""
import json
import subprocess
import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets

MANIFEST = json.loads((ROOT / "skill.json").read_text())


def mask(path, *, unit="mm", bad_label=False, fractional=False):
    # Test fixture, not an author's subject or a printed predicted volume.
    data = np.tile(np.arange(4, dtype=np.float32), (3, 2, 1))
    if bad_label:
        data.flat[-1] = 106  # parcellation is not a tissue map
    if fractional:
        data.flat[-1] = 1.5
    affine = np.diag([0.8, 1.0, 1.2, 1.0])
    if unit == "meter":
        affine[:3, :3] /= 1000
    image = nib.Nifti1Image(data, affine)
    image.header.set_xyzt_units(unit)
    nib.save(image, path)
    return path


def test_manifest_and_published_label_order():
    assert presets.TISSUE_LABELS == {1: "csf_ml", 2: "gray_matter_ml", 3: "white_matter_ml"}
    assert {s["key"] for s in MANIFEST["outputs"]} == set(presets.TISSUE_LABELS.values()) | {"segmented_volume_ml"}
    assert all(s["unit"] == "mL" for s in MANIFEST["outputs"])
    assert MANIFEST["validation"]["status"] == "draft"
    assert MANIFEST["inputs_status"] == "draft"
    age = next(s for s in MANIFEST["inputs"] if s["key"] == "age")
    assert age["range"] == list(presets.AGE_RANGE)


def test_report_conserves_physical_volume_and_has_paper_card(tmp_path):
    source = mask(tmp_path / "tissue.nii.gz")
    out = tmp_path / "out"
    assert report.main(["--tissue-map", str(source), "--out", str(out)]) == 0
    values = {k: v["value"] for k, v in json.loads((out / "result.json").read_text())["outputs"].items()}
    image = nib.load(source)
    # Independent dimensional identity, not a purported printed example.
    physical_ml = np.count_nonzero(image.get_fdata()) * np.prod(image.header.get_zooms()) / 1000
    assert values["segmented_volume_ml"] == pytest.approx(physical_ml)
    assert sum(values[k] for k in presets.TISSUE_LABELS.values()) == pytest.approx(values["segmented_volume_ml"])
    for label, key in presets.TISSUE_LABELS.items():
        assert values[key] == pytest.approx(np.count_nonzero(image.get_fdata() == label) * np.prod(image.header.get_zooms()) / 1000)
    text = (out / "report.md").read_text()
    assert "10.1038/s41746-026-02894-x" in text.split("## 个人结果")[0]
    assert presets.BOUNDARY in text
    assert "待复现" in text
    assert "96.94" not in text


def test_meter_and_mm_geometry_give_same_volume(tmp_path):
    mm = report.measure_tissues(mask(tmp_path / "mm.nii.gz"))
    meter = report.measure_tissues(mask(tmp_path / "m.nii.gz", unit="meter"))
    assert mm == pytest.approx(meter)


@pytest.mark.parametrize("options", [{"unit": "unknown"}, {"bad_label": True}, {"fractional": True}])
def test_invalid_image_exits_three_without_results(tmp_path, options):
    source = mask(tmp_path / "tissue.nii.gz", **options)
    out = tmp_path / "out"
    result = subprocess.run([sys.executable, str(ROOT / "scripts/personal_report.py"), "--tissue-map", str(source), "--out", str(out)], capture_output=True)
    assert result.returncode == 3
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())
    assert presets.BOUNDARY in (out / "report.md").read_text()


def test_age_outside_scope_and_missing_input_exit_three(tmp_path):
    source = mask(tmp_path / "tissue.nii.gz")
    for args in [[], ["--tissue-map", str(source), "--age", "101"], ["--tissue-map", str(source), "--age", "nan"]]:
        out = tmp_path / "out"
        assert report.main([*args, "--out", str(out)]) == 3
        assert (out / "problems.json").exists()


def test_explicit_unit_only_resolves_absent_metadata(tmp_path):
    unknown = mask(tmp_path / "unknown.nii.gz", unit="unknown")
    known = mask(tmp_path / "known.nii.gz")
    assert report.measure_tissues(unknown, "mm") == pytest.approx(report.measure_tissues(known))
    with pytest.raises(report.InputProblem):
        report.measure_tissues(known, "m")


def test_failure_clears_previous_numeric_result(tmp_path):
    source = mask(tmp_path / "tissue.nii.gz")
    out = tmp_path / "out"
    assert report.main(["--tissue-map", str(source), "--out", str(out)]) == 0
    assert report.main(["--out", str(out)]) == 3
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())


def test_raw_image_requires_skull_strip_confirmation_before_docker(tmp_path, monkeypatch):
    source = mask(tmp_path / "brain.nii.gz")
    monkeypatch.setattr(report, "run_model", lambda *a, **kw: pytest.fail("must validate before inference"))
    assert report.main(["--image", str(source), "--out", str(tmp_path / "out")]) == 3


def test_wrong_unit_is_reported_as_input_problem(tmp_path):
    source = mask(tmp_path / "tissue.nii.gz")
    out = tmp_path / "out"
    assert report.main(["--tissue-map", str(source), "--spatial-unit", "mg/dL", "--out", str(out)]) == 3
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())


def test_docker_orchestration_stages_mm_and_keeps_inference_offline(tmp_path, monkeypatch):
    """Mock the runtime contract only; this does not validate BrainSeg inference."""
    source = mask(tmp_path / "input.nii.gz", unit="meter")
    original = source.read_bytes()
    commands = []
    monkeypatch.setattr(report.shutil, "which", lambda _: "/usr/bin/docker")

    def fake_run(command, **kwargs):
        commands.append(command)
        if "tissue" in command:
            stage = Path(command[command.index("-v") + 1].split(":")[0])
            staged = nib.load(stage / "subject/brain.nii.gz")
            assert staged.header.get_xyzt_units()[0] == "mm"
            assert abs(np.linalg.det(staged.affine[:3, :3])) == pytest.approx(abs(np.linalg.det(nib.load(source).affine[:3, :3])) * 1000 ** 3)
            target = stage / "work/tissue/subject/pred_tissue.nii.gz"
            target.parent.mkdir(parents=True)
            mask(target, unit="unknown")  # upstream writer may omit units
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(report.subprocess, "run", fake_run)
    out = tmp_path / "out"
    assert report.main(["--image", str(source), "--skull-stripped", "--out", str(out)]) == 0
    assert source.read_bytes() == original
    runs = [c for c in commands if "run" in c]
    assert [c[c.index(presets.IMAGE) + 1] for c in runs] == ["preprocess", "tissue"]
    assert all(c[c.index("--network") + 1] == "none" for c in runs)
    provenance = json.loads((out / "provenance.json").read_text())
    assert provenance["image"] == presets.IMAGE


def test_runtime_failure_is_not_a_missing_medical_measurement(tmp_path, monkeypatch):
    source = mask(tmp_path / "brain.nii.gz")
    monkeypatch.setattr(report.shutil, "which", lambda _: None)
    out = tmp_path / "out"
    assert report.main(["--image", str(source), "--skull-stripped", "--out", str(out)]) == 1
    problems = json.loads((out / "problems.json").read_text())["problems"]
    assert problems[0]["kind"] == "runtime"
    assert all(v["value"] is None for v in json.loads((out / "result.json").read_text())["outputs"].values())
