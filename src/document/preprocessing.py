"""
Image loading, resizing, and normalization for the document forgery pipeline.

This module is the shared entry point for turning an arbitrary uploaded
image (JPG/PNG, any size, any color mode) into a well-formed RGB array
that both the ELA module (src/document/ela.py) and the ResNet18 model
(src/document/model.py, Phase 4) can rely on.

Two separate resize paths are exposed:
  - load_image(): loads at original resolution, RGB-normalized. Used by
    ela.py, since ELA needs to inspect real compression artefacts —
    resizing before ELA would distort or erase the very signal we're
    trying to detect.
  - prepare_for_model(): resizes/normalizes to the exact tensor shape
    ResNet18 expects. Used only at model-inference time (Phase 5), after
    ELA has already run on the original-resolution image.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src.utils.config import load_config
from src.utils.logging import get_logger

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# ImageNet normalization stats — required because prepare_for_model() feeds
# a torchvision pretrained ResNet18 backbone (Phase 4), which was trained
# on ImageNet-normalized inputs. Using these (rather than 0-1 scaling only)
# is what makes transfer learning from pretrained weights actually work.
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


class UnsupportedImageError(ValueError):
    """Raised when a file isn't a supported, readable image."""


def load_image(path: str | Path) -> Image.Image:
    """
    Load an image from disk as a PIL Image in RGB mode, at its original
    resolution.

    - Converts any input color mode (RGBA, palette, grayscale, CMYK) to RGB,
      since ELA and ResNet18 both expect 3 channels.
    - Applies EXIF orientation correction (ImageOps.exif_transpose), since
      phone-camera photos of ID documents are frequently rotated purely via
      EXIF metadata, and both ELA and the model need the pixels themselves
      right-side-up, not just the metadata flag.
    - Deliberately does NOT resize — see module docstring for why.

    Raises UnsupportedImageError with a message suitable for direct display
    in the UI (Section 44: "This file isn't supported...") rather than
    letting a PIL exception bubble up raw.
    """
    path = Path(path)

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise UnsupportedImageError(
            f"This file isn't supported. Upload a JPG or PNG image. (got: {path.suffix or 'no extension'})"
        )

    try:
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")
            img.load()  # force full read before the `with` block closes the file
            return img
    except UnidentifiedImageError as exc:
        raise UnsupportedImageError(
            "This file isn't supported. Upload a JPG or PNG image."
        ) from exc
    except FileNotFoundError as exc:
        raise UnsupportedImageError(f"Image not found at {path}.") from exc


def prepare_for_model(image: Image.Image, input_size: int | None = None) -> np.ndarray:
    """
    Resize and normalize an already-loaded RGB image into the exact
    (H, W, 3) float32 array ResNet18 expects, ImageNet-normalized.

    input_size defaults to config.yaml's document_model.input_size (224),
    so this stays in sync with whatever the model was actually trained at
    (Phase 4) rather than hardcoding 224 in two places that could drift
    apart.

    Returns a numpy array rather than a torch.Tensor deliberately — this
    module has no torch dependency, so it can be unit-tested and reused
    (e.g. by ela.py) without pulling in the full deep-learning stack.
    src/document/inference.py (Phase 5) is responsible for the final
    numpy -> torch.Tensor conversion.
    """
    if input_size is None:
        input_size = load_config()["document_model"]["input_size"]

    resized = image.resize((input_size, input_size), Image.BILINEAR)
    array = np.asarray(resized, dtype=np.float32) / 255.0
    normalized = (array - IMAGENET_MEAN) / IMAGENET_STD
    return normalized


def to_array(image: Image.Image) -> np.ndarray:
    """
    Convert a PIL RGB image to a plain uint8 numpy array (H, W, 3),
    0-255 range, no resizing or normalization. This is the format
    src/document/ela.py operates on, since ELA needs raw pixel values
    to compute recompression differences correctly.
    """
    return np.asarray(image, dtype=np.uint8)

