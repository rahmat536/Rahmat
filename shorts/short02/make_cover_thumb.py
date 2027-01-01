#!/usr/bin/env python3
"""Compose high-CTR cover thumbnail for Short 02 on top of photorealistic split plate."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).parent
SRC = ROOT / "assets" / "plate5_cover.jpg"
OUT = ROOT / "out" / "short02_thumbnail_split.jpg"
OUT.parent.mkdir(exist_ok=True)

W, H = 1080, 1920


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main() -> None:
    base = Image.open(SRC).convert("RGBA")
    # Cover-crop to 1080x1920
    scale = max(W / base.width, H / base.height)
    nw, nh = int(base.width * scale), int(base.height * scale)
    base = base.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    base = base.crop((left, top, left + W, top + H))

    # Top and bottom dark cinematic gradients for razor-sharp readability
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(620):
        a = int(205 * (1 - y / 620) ** 1.45)
        gd.line([(0, y), (W, y)], fill=(5, 9, 18, a))
    for y in range(1180, H):
        a = int(225 * ((y - 1180) / (H - 1180)) ** 1.2)
        gd.line([(0, y), (W, y)], fill=(5, 9, 18, a))
    img = Image.alpha_composite(base, grad)
    draw = ImageDraw.Draw(img)

    # Top badge pill
    draw.rounded_rectangle([290, 128, 790, 198], radius=35, fill=(10, 15, 28, 220), outline=(251, 191, 36, 220), width=3)
    draw.text((W // 2, 163), "THE WEALTH DESK · 50% RULE", font=font(27), fill=(253, 230, 138), anchor="mm")

    # Hero top headline
    f_big = font(118)
    f_sub = font(64)
    for dx, dy in ((0, 8), (4, 6)):
        draw.text((W // 2 + dx, 315 + dy), "+$3,000", font=f_big, fill=(0, 0, 0, 190), anchor="mm")
        draw.text((W // 2 + dx, 430 + dy), "RAISE?", font=f_big, fill=(0, 0, 0, 190), anchor="mm")
    draw.text((W // 2, 315), "+$3,000", font=f_big, fill=(255, 255, 255), anchor="mm")
    draw.text((W // 2, 430), "RAISE?", font=f_big, fill=(251, 191, 36), anchor="mm")
    draw.rounded_rectangle([240, 494, 840, 568], radius=37, fill=(6, 10, 18, 215), outline=(255, 255, 255, 85), width=2)
    draw.text((W // 2, 531), "DO THIS FIRST", font=font(52), fill=(248, 250, 252), anchor="mm")

    # Center split comparison pills
    # Left pill (Creep)
    draw.rounded_rectangle([48, 1210, 512, 1460], radius=30, fill=(32, 12, 14, 228), outline=(249, 115, 22, 235), width=4)
    draw.text((280, 1265), "CREEP ($500/mo)", font=font(30), fill=(253, 186, 116), anchor="mm")
    draw.text((280, 1345), "$479K", font=font(78), fill=(255, 255, 255), anchor="mm")
    draw.text((280, 1416), "25 YEARS", font=font(24), fill=(203, 213, 225), anchor="mm")

    # Right pill (50% Rule)
    draw.rounded_rectangle([568, 1210, 1032, 1460], radius=30, fill=(8, 32, 26, 232), outline=(52, 211, 153, 240), width=4)
    draw.text((800, 1265), "50% RULE ($1.5K)", font=font(30), fill=(110, 231, 183), anchor="mm")
    draw.text((800, 1345), "$1.44M", font=font(78), fill=(254, 243, 199), anchor="mm")
    draw.text((800, 1416), "25 YEARS", font=font(24), fill=(167, 243, 208), anchor="mm")

    # Bottom glowing gap badge
    draw.rounded_rectangle([110, 1528, 970, 1712], radius=42, fill=(24, 18, 6, 240), outline=(251, 191, 36, 255), width=5)
    draw.text((W // 2, 1582), "SAME EXACT RAISE", font=font(30), fill=(253, 230, 138), anchor="mm")
    draw.text((W // 2, 1656), "+$957K GAP", font=font(84), fill=(255, 255, 255), anchor="mm")

    img.convert("RGB").save(OUT, quality=94, optimize=True)
    print(f"Saved cover thumbnail -> {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
