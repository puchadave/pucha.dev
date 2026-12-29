#!/usr/bin/env python3
"""Generate lightweight WebP derivatives from official PUCHA|DEV brand artwork."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "banner_link_puchadev_v3.jpeg"
TARGET = ROOT / "assets" / "brand" / "pucha-main-banner.webp"

def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Official banner not found: {SOURCE}")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE) as image:
        image = image.convert("RGB")
        image.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
        image.save(TARGET, "WEBP", quality=84, method=6)
    print(f"Generated {TARGET.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
