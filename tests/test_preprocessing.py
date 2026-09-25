"""
Tests for src/document/preprocessing.py (Phase 2).
"""

import numpy as np
import pytest
from PIL import Image

from src.document.preprocessing import (
    UnsupportedImageError,
    load_image,
    prepare_for_model,
    to_array,
)


def _make_test_jpeg(path, size=(300, 200), mode="RGB"):
    img = Image.new(mode, size, color=(120, 140, 160))
    img.save(path, format="JPEG", quality=90)
    return path


def test_load_image_returns_rgb(tmp_path):
    path = _make_test_jpeg(tmp_path / "sample.jpg")
    img = load_image(path)
    assert img.mode == "RGB"
    assert img.size == (300, 200)


def test_load_image_converts_non_rgb_modes(tmp_path):
    path = tmp_path / "sample_l.jpg"
    Image.new("L", (100, 100), color=128).save(path, format="JPEG")
    img = load_image(path)
    assert img.mode == "RGB"


def test_load_image_rejects_unsupported_extension(tmp_path):
    path = tmp_path / "sample.gif"
    Image.new("RGB", (10, 10)).save(path, format="GIF")
    with pytest.raises(UnsupportedImageError):
        load_image(path)


def test_load_image_rejects_missing_file(tmp_path):
    with pytest.raises(UnsupportedImageError):
        load_image(tmp_path / "does_not_exist.jpg")


def test_load_image_rejects_corrupt_file(tmp_path):
    path = tmp_path / "corrupt.jpg"
    path.write_bytes(b"not actually an image")
    with pytest.raises(UnsupportedImageError):
        load_image(path)


def test_prepare_for_model_shape_and_normalization():
    img = Image.new("RGB", (500, 400), color=(255, 255, 255))
    array = prepare_for_model(img, input_size=224)
    assert array.shape == (224, 224, 3)
    assert array.dtype == np.float32
    # A pure white pixel, ImageNet-normalized, should not equal raw [1,1,1]
    assert not np.allclose(array[0, 0], [1.0, 1.0, 1.0])


def test_to_array_matches_image_dimensions():
    img = Image.new("RGB", (64, 48), color=(10, 20, 30))
    arr = to_array(img)
    assert arr.shape == (48, 64, 3)
    assert arr.dtype == np.uint8
    assert tuple(arr[0, 0]) == (10, 20, 30)
