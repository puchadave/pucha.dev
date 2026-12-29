#!/usr/bin/env python3
"""Generate lightweight WebP derivatives from official PUCHA|DEV brand artwork."""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "banner_link_puchadev_v3.jpeg"
TARGET = ROOT / "assets" / "brand" / "pucha-main-banner.webp"\nLOGO_SOURCE = ROOT / "assets" / "brand-source" / "pucha-logo-schrift.png"\nLOGO_TARGET = ROOT / "assets" / "brand" / "pucha-logo-schrift.webp"

def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Official banner not found: {SOURCE}")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE) as image:
        image = image.convert("RGB")
        image.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
        image.save(TARGET, "WEBP", quality=84, method=6)
    print(f"Generated {TARGET.relative_to(ROOT)}")

    if not LOGO_SOURCE.is_file():
        raise FileNotFoundError(f"Official PUCHA|DEV logo_schrift.png missing: {LOGO_SOURCE}")
    with Image.open(LOGO_SOURCE) as opened:
        logo = ImageOps.exif_transpose(opened)
        if logo.mode not in ("RGB", "RGBA"):
            logo = logo.convert("RGBA" if "A" in logo.getbands() or "transparency" in logo.info else "RGB")
        logo.thumbnail((720, 720), Image.Resampling.LANCZOS)
        LOGO_TARGET.parent.mkdir(parents=True, exist_ok=True)
        logo.save(LOGO_TARGET, "WEBP", quality=91, method=6)
    print(f"Generated {LOGO_TARGET.relative_to(ROOT)} ({logo.width}x{logo.height}, {LOGO_TARGET.stat().st_size:,} bytes)")
    LOGO_SOURCE.unlink()

if __name__ == "__main__":
    main()
