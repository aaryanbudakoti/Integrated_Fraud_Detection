from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageEnhance

def compute_ela(input_path, output_path=None, quality=90, scale=15):
    """Compute a simple Error Level Analysis image."""
    img = Image.open(input_path).convert("RGB")
    tmp = Path(str(input_path) + ".ela_tmp.jpg")
    img.save(tmp, "JPEG", quality=quality)
    recompressed = Image.open(tmp).convert("RGB")
    original = np.array(img).astype(np.int16)
    recompressed_np = np.array(recompressed).astype(np.int16)
    diff = np.abs(original - recompressed_np).astype(np.uint8)
    diff = np.max(diff, axis=2)
    diff = np.clip(diff * scale, 0, 255).astype(np.uint8)
    ela = cv2.cvtColor(diff, cv2.COLOR_GRAY2RGB)
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_path), cv2.cvtColor(ela, cv2.COLOR_RGB2BGR))
    try:
        tmp.unlink()
    except OSError:
        pass
    return ela
