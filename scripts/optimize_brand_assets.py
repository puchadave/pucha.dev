#!/usr/bin/env python3
"""Download-derived, responsive WebP versions of official PUCHA|DEV imagery."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "brand-source"
TARGET = ROOT / "assets" / "brand"
RESPONSIVE_WIDTHS = (640, 960, 1280, 1920)

def open_rgb(path: Path) -> Image.Image:
    with Image.open(path) as opened:
        image = ImageOps.exif_transpose(opened)
        return image.convert("RGB")

def save_logo() -> dict:
    source = SOURCE / "pucha-logo-schrift.png"
    target = TARGET / "pucha-logo-schrift.webp"
    if not source.is_file():
        raise FileNotFoundError(f"Official logo_schrift.png missing: {source}")
    with Image.open(source) as opened:
        original_size = opened.size
        image = ImageOps.exif_transpose(opened).convert("RGBA")
        alpha = image.getchannel("A")
        visible = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
        source_bounds = visible
        if visible:
            left, top, right, bottom = visible
            pad_x = max(18, round((right - left) * 0.035))
            pad_y = max(18, round((bottom - top) * 0.08))
            crop = (
                max(0, left - pad_x),
                max(0, top - pad_y),
                min(image.width, right + pad_x),
                min(image.height, bottom + pad_y),
            )
            image = image.crop(crop)
        image.thumbnail((1600, 1000), Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, "WEBP", quality=94, method=6, exact=True)
        info = {
            "source": "puchadave/assets/assets/img/puchadev/logo_schrift.png",
            "output": target.relative_to(ROOT).as_posix(),
            "source_width": original_size[0],
            "source_height": original_size[1],
            "visible_alpha_bounds": source_bounds,
            "width": image.width,
            "height": image.height,
            "aspect_ratio": round(image.width / image.height, 4),
            "bytes": target.stat().st_size,
            "alpha": True,
        }
    print(
        f"LOGO: source={info['source_width']}x{info['source_height']}; "
        f"output={info['width']}x{info['height']} ({info['aspect_ratio']}:1); "
        f"{info['bytes']:,} bytes; alpha={info['alpha']}"
    )
    source.unlink()
    return info

def save_responsive(source_name: str, stem: str, quality: int = 86) -> list[dict]:
    source = SOURCE / source_name
    if not source.is_file():
        raise FileNotFoundError(f"Official image missing: {source}")
    image = open_rgb(source)
    results = []
    for requested_width in RESPONSIVE_WIDTHS:
        width = min(requested_width, image.width)
        if any(item["width"] == width for item in results):
            continue
        height = round(image.height * width / image.width)
        resized = image.resize((width, height), Image.Resampling.LANCZOS) if width != image.width else image.copy()
        target = TARGET / f"{stem}-{width}.webp"
        resized.save(target, "WEBP", quality=quality, method=6)
        results.append({
            "output": target.relative_to(ROOT).as_posix(),
            "width": width,
            "height": height,
            "bytes": target.stat().st_size,
        })
        print(f"IMAGE: {stem} {width}x{height}; {target.stat().st_size:,} bytes")
    source.unlink()
    return results

def save_social_preview() -> dict:
    source = SOURCE / "pucha-main-banner.jpeg"
    target = TARGET / "pucha-main-banner-og.jpg"
    image = open_rgb(source)
    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    image.save(target, "JPEG", quality=84, optimize=True, progressive=True, subsampling=1)
    result = {
        "output": target.relative_to(ROOT).as_posix(),
        "width": image.width,
        "height": image.height,
        "bytes": target.stat().st_size,
    }
    print(f"OG IMAGE: {image.width}x{image.height}; {target.stat().st_size:,} bytes")
    return result

def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    report = {
        "logo": save_logo(),
        "social_preview": save_social_preview(),
        "homepage_banner": save_responsive("pucha-main-banner.jpeg", "pucha-main-banner", 86),
        "it_infrastructure": save_responsive("IT-Infra-1.jpeg", "it-infra", 85),
        "cybersecurity": save_responsive("Cybersec-2.jpeg", "cybersec", 85),
        "profile_portrait": save_responsive("me.jpeg", "profile-photo", 88),
        "brand_origin": save_responsive("Von-SUSE-zu-PUCHA_DEV.png", "brand-origin", 88),
    }
    report_path = TARGET / "asset-optimization-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Asset report: {report_path.relative_to(ROOT)}")
    for item in SOURCE.glob("*"):
        if item.is_file():
            raise RuntimeError(f"Unexpected unprocessed asset remains: {item}")
    SOURCE.rmdir()

if __name__ == "__main__":
    main()
