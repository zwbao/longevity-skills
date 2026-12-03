"""Input/report contract tests, NOT a reproduction of image-to-vector inference.

The paper prints 182 × 218 × 182 input voxels and 128 latent dimensions
(Methods, Unsupervised deep neural network for representing FA maps).
Source Data Fig.2a_1.csv prints vectors but provides no paired input images.
The published first vector is used ONLY to test report serialization with a
stubbed inference function. Synthetic image values are not paper examples.
"""
import json
import sys
from pathlib import Path

import nibabel as nib
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import personal_report as report
import presets


def test_published_architecture_dimensions():
    assert presets.IMAGE_SHAPE == (182, 218, 182)
    assert presets.LATENT_DIM == 128
    declared = report.MANIFEST
    assert len(declared["outputs"]) == 128
    assert declared["validation"]["status"] == "draft"
    fa = next(x for x in declared["inputs"] if x["key"] == "fa_map_fraction")
    assert fa["unit"] == "1"
    assert tuple(fa["range"]) == presets.FA_RANGE


@pytest.fixture
def image_path(tmp_path):
    data = np.zeros(presets.IMAGE_SHAPE, dtype=np.float32)
    data[40:100, 50:150, 40:100] = 0.4
    data[60:80, 70:100, 60:80] = 0.8
    path = tmp_path / "synthetic.nii.gz"
    nib.save(nib.Nifti1Image(data, presets.IMAGE_AFFINE), path)
    return path


def run_args(path, out):
    return ["--fa-map", str(path), "--registered-mni", "--out", str(out)]


@pytest.mark.parametrize("mode", ["missing", "unit", "range", "shape", "affine", "empty", "nan", "registration"])
def test_invalid_input_stops_before_model(tmp_path, image_path, monkeypatch, mode):
    def forbidden(*args, **kwargs):
        pytest.fail("invalid input must not download or run a model")
    monkeypatch.setattr(report, "infer", forbidden)
    out = tmp_path / "out"
    args = run_args(image_path, out)
    if mode == "missing":
        args = ["--out", str(out)]
    elif mode == "unit":
        args += ["--fa-unit", "mg/dL"]
    elif mode == "registration":
        args.remove("--registered-mni")
    else:
        img = nib.load(image_path)
        data = img.get_fdata()
        affine = img.affine.copy()
        if mode == "range": data[70, 80, 70] = 40  # e.g. percent mistaken for fraction
        if mode == "shape": data = data[::2]
        if mode == "affine": affine[0, 3] += 10
        if mode == "empty": data[:] = 0
        if mode == "nan": data[70, 80, 70] = np.nan
        nib.save(nib.Nifti1Image(data, affine), image_path)
    assert report.main(args) == 3
    assert json.loads((out / "problems.json").read_text())["problems"]
    assert not (out / "result.json").exists()
    text = (out / "report.md").read_text()
    assert text.index("论文卡片") < text.index("输入没有通过")
    assert "边界" in text


def test_published_vector_serialization_only(tmp_path, image_path, monkeypatch):
    """Printed QT0..QT127 are payload fixtures, not expected model outputs."""
    published = json.loads((ROOT / "tests/fixtures/published_vector.json").read_text())
    monkeypatch.setattr(report, "infer", lambda *a, **k: list(published.values()))
    out = tmp_path / "out"
    assert report.main(run_args(image_path, out)) == 0
    result = json.loads((out / "result.json").read_text())["outputs"]
    assert {k: v["value"] for k, v in result.items()} == published
    text = (out / "report.md").read_text()
    assert "不能换算为脑龄" in text
    assert "边界" in text
    assert not (out / "problems.json").exists()
    # A failed rerun must remove a previous successful result.
    assert report.main(["--out", str(out)]) == 3
    assert not (out / "result.json").exists()


def test_normalization_matches_published_code(image_path):
    data = nib.load(image_path).get_fdata()
    normalized = report.normalize(data)
    nonzero = data[data != 0]
    # Upstream dataset.py uses nonzero statistics on ALL voxels, background included.
    np.testing.assert_array_equal(normalized, ((data - nonzero.mean()) / nonzero.std()).astype(np.float32))


def test_incomplete_encoder_weights_are_rejected():
    from model import load_encoder_state
    with pytest.raises(RuntimeError):
        load_encoder_state({})
