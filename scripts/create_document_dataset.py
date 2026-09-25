from pathlib import Path
import random
from PIL import Image, ImageDraw
from src.utils.config import load_config

def tamper(img, out, idx):
    edited = img.copy()
    d = ImageDraw.Draw(edited)
    x1 = random.randint(50, 250)
    y1 = random.randint(50, 250)
    x2 = min(img.width-10, x1+random.randint(80, 220))
    y2 = min(img.height-10, y1+random.randint(60, 160))
    d.rectangle((x1,y1,x2,y2), fill=(240,169,58))
    edited.save(out / f"forged_{idx:05d}.jpg", quality=random.choice([60,70,80]))

def main():
    cfg = load_config()
    root = Path(cfg["_root"])
    src = root / "data/raw/documents"
    out_g = root / "data/processed/document/genuine"
    out_f = root / "data/processed/document/forged"
    out_g.mkdir(parents=True, exist_ok=True)
    out_f.mkdir(parents=True, exist_ok=True)
    images = list(src.rglob("*.jpg")) + list(src.rglob("*.png"))
    if not images:
        print("No source images found. Put MIDV-2020 images under data/raw/documents first.")
        return
    for i, p in enumerate(images):
        img = Image.open(p).convert("RGB")
        img.save(out_g / f"genuine_{i:05d}.jpg", quality=95)
        tamper(img, out_f, i)
    print(f"Created {len(images)} genuine and {len(images)} synthetic forged samples.")

if __name__ == "__main__":
    main()
