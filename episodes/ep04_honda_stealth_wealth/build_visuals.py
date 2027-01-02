#!/usr/bin/env python3
"""build_visuals.py — The Wealth Desk Ep. 04
Generates 100% fresh 1280x720 warm 2D comic-storybook styled scenes, cinematic crops,
and crisp verified-math financial graphic cards anchored to finance_data.json.
Every frame keeps the bottom 16% clean and darker for burned-in uppercase subtitles.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
PLATES = ROOT / "assets" / "plates"
SCENES = ROOT / "assets" / "scenes"
SCENES.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720

DATA = json.loads((ROOT / "finance_data.json").read_text())
HIST = DATA["history"]

def load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

def load_plate(name):
    im = Image.open(PLATES / name).convert("RGB")
    if im.size != (W, H):
        # Center-crop cleanly to 16:9 before resizing
        tw, th = W, H
        rw, rh = im.size
        target_ratio = tw / th
        cur_ratio = rw / rh
        if cur_ratio > target_ratio:
            nw = int(rh * target_ratio)
            x0 = (rw - nw) // 2
            im = im.crop((x0, 0, x0 + nw, rh))
        else:
            nh = int(rw / target_ratio)
            y0 = (rh - nh) // 2
            im = im.crop((0, y0, rw, y0 + nh))
        im = im.resize((tw, th), Image.LANCZOS)
    return im

def add_bottom_safe_band(im, strength=0.68):
    """Darken bottom 16% smoothly for crystal-clear burned-in subtitles."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    y_start = int(H * 0.78)
    for y in range(y_start, H):
        t = (y - y_start) / (H - y_start)
        alpha = int(255 * strength * (t ** 1.35))
        d.line([(0, y), (W, y)], fill=(8, 12, 18, alpha))
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

def soft_vignette(im, amt=0.32):
    arr = np.asarray(im, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W / 2) / (W / 2)
    ny = (yy - H / 2) / (H / 2)
    dist = np.sqrt(nx ** 2 + ny ** 2)
    mask = np.clip(1.0 - amt * (dist ** 2.2) / 2.0, 0.52, 1.0)
    arr = np.clip(arr * mask[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def make_bg(plate_name, blur=14, brightness=0.36, tint=(12, 18, 28, 110)):
    im = load_plate(plate_name).filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(brightness)
    ov = Image.new("RGBA", (W, H), tint)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def draw_comic_panel(draw, xy, fill=(17, 24, 39, 232), outline=(10, 10, 14), border=4, radius=20):
    x0, y0, x1, y1 = xy
    # Hard offset comic drop shadow
    draw.rounded_rectangle((x0 + 7, y0 + 7, x1 + 7, y1 + 7), radius=radius, fill=(5, 7, 10, 175))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=fill, outline=outline, width=border)

def draw_kicker(draw, text, x=80, y=52, bg=(251, 191, 36), fg=(17, 24, 39)):
    f = load_font(20, True)
    bb = draw.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    draw.rounded_rectangle((x, y, x + tw + 34, y + 36), radius=10, fill=bg, outline=(10, 10, 14), width=3)
    draw.text((x + 17, y + 6), text, font=f, fill=fg)

def finish(im, name):
    im = add_bottom_safe_band(soft_vignette(im, 0.25), strength=0.66)
    out = SCENES / f"{name}.jpg"
    im.save(out, "JPEG", quality=93, optimize=True)
    print(f"  saved {out.name}")

def build_all():
    # --- Pure Hero Plates ---
    p1 = load_plate("plate_01_steakhouse.jpg")
    finish(p1, "steakhouse")

    # Tight cinematic reaction crop on Derek + BMW key fob + Scotch
    derek_cu = p1.crop((470, 50, 1344, 542)).resize((W, H), Image.LANCZOS)
    derek_cu = ImageEnhance.Contrast(derek_cu).enhance(1.06)
    finish(derek_cu, "steakhouse_derek_cu")

    p2 = load_plate("plate_02_apartment_2010.jpg")
    finish(p2, "apartment_2010")

    # Cool evening blue-blinds mood variant for Ch 2 cubicle
    p3 = load_plate("plate_03_hr_checkbox.jpg")
    finish(p3, "hr_checkbox")
    cub = ImageEnhance.Color(p3).enhance(0.85)
    cub = Image.alpha_composite(cub.convert("RGBA"), Image.new("RGBA", (W, H), (24, 48, 86, 48))).convert("RGB")
    finish(cub, "cubicle_2010")

    p5 = load_plate("plate_05_tax_jars.jpg")
    finish(p5, "tax_jars")

    # --- 1. Phone Reveal (Exact 4-Account Balance Sheet) ---
    im = make_bg("plate_01_steakhouse.jpg", blur=16, brightness=0.38, tint=(8, 16, 20, 135)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "FRIDAY 7:40 PM  ·  UNDER THE TABLE", 72, 48, bg=(52, 211, 153), fg=(10, 18, 14))
    d.text((72, 102), "Four Quiet Accounts", font=load_font(48, True), fill=(248, 250, 252))
    d.text((72, 160), "Built on an IT salary. Zero inheritance. Zero crypto gamble.", font=load_font(23, False), fill=(203, 213, 225))

    # Stylized phone frame center-right
    draw_comic_panel(d, (72, 218, 760, 565), fill=(15, 23, 36, 238), border=4, radius=20)
    rows = [
        ("401(k) Retirement", f"${DATA['final_balances']['401k']:,}", "Auto-escalated + 5% match", (52, 211, 153)),
        ("Roth IRA", f"${DATA['final_balances']['roth_ira']:,}", "Tax-free growth forever", (96, 165, 250)),
        ("HSA Vault", f"${DATA['final_balances']['hsa']:,}", "Triple-tax advantaged", (251, 191, 36)),
        ("Taxable Brokerage", f"${DATA['final_balances']['brokerage']:,}", "No Car Payment Rule", (251, 146, 60)),
    ]
    ry = 244
    for lbl, val, sub, col in rows:
        d.ellipse((104, ry + 14, 122, ry + 32), fill=col, outline=(10, 10, 14), width=2)
        d.text((140, ry), lbl, font=load_font(27, True), fill=(248, 250, 252))
        d.text((140, ry + 33), sub, font=load_font(17, False), fill=(148, 163, 184))
        vb = d.textbbox((0, 0), val, font=load_font(31, True))
        d.text((726 - (vb[2] - vb[0]), ry + 8), val, font=load_font(31, True), fill=col)
        if lbl != "Taxable Brokerage":
            d.line([(104, ry + 66), (726, ry + 66)], fill=(51, 65, 85), width=2)
        ry += 78

    # Phone card on right with giant total
    draw_comic_panel(d, (810, 118, 1202, 565), fill=(11, 19, 28, 248), outline=(52, 211, 153), border=5, radius=36)
    d.rounded_rectangle((946, 134, 1066, 152), radius=9, fill=(30, 41, 59))
    d.text((878, 200), "TOTAL NET WORTH", font=load_font(22, True), fill=(148, 163, 184))
    d.text((845, 252), f"${DATA['final_balances']['net_worth']:,}", font=load_font(56, True), fill=(52, 211, 153))
    d.text((882, 326), "AGE 40  ·  2026", font=load_font(22, True), fill=(251, 191, 36))
    d.line([(856, 378), (1156, 378)], fill=(51, 65, 85), width=2)
    d.text((858, 404), "You put in:", font=load_font(20, False), fill=(203, 213, 225))
    d.text((1026, 404), "$525,040", font=load_font(22, True), fill=(248, 250, 252))
    d.text((858, 444), "Free match:", font=load_font(20, False), fill=(203, 213, 225))
    d.text((1036, 444), "$79,700", font=load_font(22, True), fill=(251, 191, 36))
    d.text((858, 484), "Growth (58%):", font=load_font(20, False), fill=(203, 213, 225))
    d.text((1020, 484), "$832,430", font=load_font(22, True), fill=(52, 211, 153))
    finish(im.convert("RGB"), "phone_reveal")

    # --- 2. Paycheck Split Card (Ch 3) ---
    im = make_bg("plate_03_hr_checkbox.jpg", blur=14, brightness=0.34, tint=(10, 20, 38, 125)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "MAY 2010  ·  THE 4-MINUTE CHECKBOX", 72, 48)
    d.text((72, 102), "Free Money Before Monday Morning", font=load_font(46, True), fill=(248, 250, 252))
    cards = [
        ("YOU CONTRIBUTE", "6%", "$2,640 / yr", "Pre-tax (~$180/mo net feel)", (96, 165, 250)),
        ("EMPLOYER MATCH", "5%", "$2,200 / yr", "83% instant return on day 1", (52, 211, 153)),
        ("YEAR 1 WORKING", "11%", "$4,840 / yr", "S&P 500 index · 0.03% ER", (251, 191, 36)),
    ]
    cx = 72
    for title, big, sub1, sub2, col in cards:
        draw_comic_panel(d, (cx, 206, cx + 356, 520), fill=(15, 23, 38, 240), border=4, radius=20)
        d.rectangle((cx + 4, 210, cx + 352, 222), fill=col)
        d.text((cx + 30, 248), title, font=load_font(20, True), fill=(148, 163, 184))
        d.text((cx + 30, 294), big, font=load_font(84, True), fill=col)
        d.text((cx + 30, 412), sub1, font=load_font(30, True), fill=(248, 250, 252))
        d.text((cx + 30, 458), sub2, font=load_font(19, False), fill=(203, 213, 225))
        cx += 390
    finish(im.convert("RGB"), "paycheck_split")

    # --- 3. Honda Rule Card (Ch 4 & Ch 10) ---
    im = make_bg("plate_02_apartment_2010.jpg", blur=14, brightness=0.33, tint=(24, 20, 14, 130)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "2014  ·  THE NO CAR PAYMENT RULE", 72, 48, bg=(52, 211, 153), fg=(10, 18, 14))
    d.text((72, 102), "Keep Paying Yourself the Car Payment", font=load_font(44, True), fill=(248, 250, 252))
    d.text((72, 158), "2014 Honda Civic paid cash. Fake car payment wired straight to Brokerage.", font=load_font(23, False), fill=(226, 232, 240))
    draw_comic_panel(d, (72, 218, 1208, 560), fill=(15, 23, 36, 238), border=4, radius=20)
    # Bar ramp chart 2014..2026
    brok_years = [h for h in HIST if h["year"] >= 2014]
    bx0, by0, bw, bh = 120, 500, 1040, 230
    max_b = max(h["c_brok"] for h in brok_years)
    step = bw / len(brok_years)
    for i, h in enumerate(brok_years):
        bar_h = int((h["c_brok"] / max_b) * bh)
        x_left = int(bx0 + i * step + 8)
        x_right = int(bx0 + (i + 1) * step - 8)
        col = (251, 191, 36) if h["year"] == 2020 else (52, 211, 153)
        d.rounded_rectangle((x_left, by0 - bar_h, x_right, by0), radius=6, fill=col, outline=(10, 10, 14), width=2)
        d.text((x_left + 8, by0 + 10), f"'{str(h['year'])[2:]}", font=load_font(18, True), fill=(203, 213, 225))
        if h["year"] in (2014, 2017, 2020, 2023, 2026):
            mo = f"${h['c_brok']//12:,}/m"
            d.text((x_left - 2, by0 - bar_h - 30), mo, font=load_font(18, True), fill=col)
    d.text((120, 236), "Monthly Fake Car Payment Sent to Index Fund (2020 dipped slightly for cash cushion)", font=load_font(20, False), fill=(148, 163, 184))
    finish(im.convert("RGB"), "honda_rule_card")

    # --- 4. Cash Transfer Ledger Card (Ch 4 insert) ---
    im = make_bg("plate_05_tax_jars.jpg", blur=14, brightness=0.35, tint=(12, 18, 22, 130)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "BROKERAGE ENGINE  ·  2014–2026", 72, 48)
    d.text((72, 102), "12 Years Without a Dealership Lien", font=load_font(46, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 192, 620, 540), fill=(17, 24, 39, 238), border=4, radius=20)
    d.text((108, 228), "TYPICAL 3-YEAR LEASE CYCLE", font=load_font(22, True), fill=(248, 113, 113))
    items_bad = ["$500–$1,180/mo to lender", "Trade up every 36 months", "New bumper, higher insurance", "End balance: $0 equity"]
    yy = 290
    for it in items_bad:
        d.text((112, yy), "×  " + it, font=load_font(26, True), fill=(252, 165, 165))
        yy += 56
    draw_comic_panel(d, (660, 192, 1208, 540), fill=(11, 27, 22, 242), outline=(52, 211, 153), border=4, radius=20)
    d.text((696, 228), "MARCUS'S 2014 HONDA RULE", font=load_font(22, True), fill=(52, 211, 153))
    items_good = ["$126,000 total wired to brokerage", "Paid-off Civic for 12 years", "Low insurance & registration", "End balance: $255,407"]
    yy = 290
    for it in items_good:
        # Draw crisp vector checkmark instead of font glyph
        d.line([(700, yy + 14), (707, yy + 22), (720, yy + 6)], fill=(52, 211, 153), width=4)
        d.text((734, yy), it, font=load_font(25, True), fill=(167, 243, 208))
        yy += 56
    finish(im.convert("RGB"), "cash_transfer_card")

    # --- 5. HSA Vault Card (Ch 5) ---
    im = make_bg("plate_05_tax_jars.jpg", blur=14, brightness=0.36, tint=(18, 22, 16, 130)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "TRIPLE-TAX-ADVANTAGED  ·  2026 IRS CAP: $4,400", 72, 48, bg=(251, 191, 36))
    d.text((72, 102), "The Quietest Retirement Vault in America", font=load_font(44, True), fill=(248, 250, 252))
    steps = [
        ("1. GOING IN", "Tax-Deductible", "Lowers paycheck taxes now.\n$500 employer seed counts\ntoward the annual IRS cap.", (52, 211, 153)),
        ("2. INSIDE", "Tax-Free Growth", "Invested 100% in S&P 500.\nZero annual tax drag on\ndividends or capital gains.", (96, 165, 250)),
        ("3. COMING OUT", "Tax-Free Forever", "Pay routine bills out of\nchecking now; save receipts\nfor tax-free later payout.", (251, 191, 36)),
    ]
    sx = 72
    for tag, hd, body, col in steps:
        draw_comic_panel(d, (sx, 200, sx + 356, 468), fill=(15, 23, 36, 242), border=4, radius=18)
        d.text((sx + 26, 226), tag, font=load_font(20, True), fill=col)
        d.text((sx + 26, 266), hd, font=load_font(30, True), fill=(248, 250, 252))
        d.multiline_text((sx + 26, 326), body, font=load_font(21, False), fill=(203, 213, 225), spacing=9)
        sx += 390
    draw_comic_panel(d, (72, 492, 1208, 566), fill=(11, 27, 22, 244), outline=(52, 211, 153), border=3, radius=14)
    d.text((104, 513), "HSA Balance at Age 40 (2026):  $134,925    ·    Roth IRA (Maxed since 2013):  $248,806", font=load_font(26, True), fill=(52, 211, 153))
    finish(im.convert("RGB"), "hsa_vault_card")

    # --- 6. First $100K Staircase Card (Ch 6) ---
    im = make_bg("plate_03_hr_checkbox.jpg", blur=15, brightness=0.30, tint=(10, 18, 24, 145)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "2010–2015  ·  THE HARDEST MILESTONE", 72, 48, bg=(52, 211, 153), fg=(10, 18, 14))
    d.text((72, 102), "The First $100K Takes Five Quiet Years", font=load_font(44, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 190, 1208, 558), fill=(13, 20, 32, 244), border=4, radius=20)
    early = [h for h in HIST if h["year"] <= 2015]
    mx = 140000
    x0, y0, cw, ch_h = 130, 498, 1020, 240
    # $100K target line
    y_100 = y0 - int((100000 / mx) * ch_h)
    d.line([(x0 - 20, y_100), (x0 + cw, y_100)], fill=(251, 191, 36), width=3)
    d.text((x0 - 16, y_100 - 30), "$100,000 INFLECTION LINE", font=load_font(19, True), fill=(251, 191, 36))
    step = cw / len(early)
    for i, h in enumerate(early):
        bh = int((h["net_worth"] / mx) * ch_h)
        xl = int(x0 + i * step + 28)
        xr = int(x0 + (i + 1) * step - 28)
        col = (52, 211, 153) if h["net_worth"] >= 100000 else (96, 165, 250)
        d.rounded_rectangle((xl, y0 - bh, xr, y0), radius=8, fill=col, outline=(10, 10, 14), width=3)
        lbl = f"${h['net_worth']:,}"
        lb = d.textbbox((0, 0), lbl, font=load_font(20, True))
        ly = y0 - bh - 34 if h["year"] != 2014 else y0 - bh + 12
        lcol = (248, 250, 252) if h["year"] != 2014 else (10, 18, 28)
        d.text(((xl + xr) // 2 - (lb[2] - lb[0]) // 2, ly), lbl, font=load_font(20, True), fill=lcol)
        yr_lbl = f"{h['year']}"
        yb = d.textbbox((0, 0), yr_lbl, font=load_font(20, True))
        d.text(((xl + xr) // 2 - (yb[2] - yb[0]) // 2, y0 + 12), yr_lbl, font=load_font(20, True), fill=(203, 213, 225))
    finish(im.convert("RGB"), "first_100k_card")

    # --- 7. Quiet Years Chart (Ch 7, 2015–2019) ---
    im = make_bg("plate_02_apartment_2010.jpg", blur=14, brightness=0.30, tint=(12, 18, 26, 145)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "2015–2019  ·  THE BORING MIDDLE", 72, 48)
    d.text((72, 102), "Four Quiet Years: $125K to $401K", font=load_font(46, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 192, 1208, 558), fill=(13, 20, 32, 244), border=4, radius=20)
    mid = [h for h in HIST if 2015 <= h["year"] <= 2019]
    x0, y0, cw, ch_h, mx = 140, 492, 990, 225, 450000
    pts = []
    for i, h in enumerate(mid):
        px = x0 + int((i / (len(mid) - 1)) * cw)
        py = y0 - int((h["net_worth"] / mx) * ch_h)
        pts.append((px, py))
    poly = [(pts[0][0], y0)] + pts + [(pts[-1][0], y0)]
    d.polygon(poly, fill=(52, 211, 153, 55))
    d.line(pts, fill=(52, 211, 153), width=7)
    for (px, py), h in zip(pts, mid):
        col = (248, 113, 113) if h["return_pct"] < 0 else (52, 211, 153)
        d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=col, outline=(10, 10, 14), width=3)
        lbl = f"${h['net_worth']//1000}K"
        d.text((px - 32, py - 42), lbl, font=load_font(24, True), fill=(248, 250, 252))
        sub = f"{h['year']} ({h['return_pct']:+.1f}%)"
        sb = d.textbbox((0, 0), sub, font=load_font(18, True))
        d.text((px - (sb[2] - sb[0]) // 2, y0 + 16), sub, font=load_font(18, True), fill=col if h["return_pct"] < 0 else (203, 213, 225))
    finish(im.convert("RGB"), "quiet_years_chart")

    # --- 8. Mistake Fee Drag Card (Ch 8) ---
    im = make_bg("plate_01_steakhouse.jpg", blur=15, brightness=0.30, tint=(32, 12, 14, 150)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "THE 2014 MISTAKE  ·  HIGH-FEE MUTUAL FUND", 72, 48, bg=(239, 68, 68), fg=(255, 255, 255))
    d.text((72, 102), "What a 5.75% Load + 1.15% Fee Actually Cost", font=load_font(42, True), fill=(248, 250, 252))
    m = DATA["mistake_load_fund"]
    boxes = [
        ("DAY 1 GONE", f"-${m['upfront_load_fee']:.0f}", "5.75% sales load\nbefore 1c moved", (248, 113, 113)),
        ("SOLD IN 2017", f"-${m['locked_gap_2017']:,.0f}", "3-yr drag vs 0.03%\nS&P 500 index fund", (251, 146, 60)),
        ("2026 COST", f"-${m['compounded_cost_2026']:,.0f}", "Opportunity cost\ncompounded 9 yrs", (251, 191, 36)),
        ("IF HELD 13 YRS", f"-${m['full_13y_gap_2026']:,.0f}", "Quiet wealth stolen\non just $10,000", (239, 68, 68)),
    ]
    bx = 72
    for hd, val, desc, col in boxes:
        draw_comic_panel(d, (bx, 212, bx + 264, 520), fill=(22, 16, 22, 244), outline=col, border=4, radius=18)
        d.text((bx + 24, 244), hd, font=load_font(20, True), fill=(203, 213, 225))
        d.text((bx + 24, 300), val, font=load_font(52, True), fill=col)
        d.multiline_text((bx + 24, 396), desc, font=load_font(20, False), fill=(226, 232, 240), spacing=8)
        bx += 292
    finish(im.convert("RGB"), "mistake_fee_card")

    # --- 9. March 2020 Crisis Card (Ch 9 & Ch 11) ---
    im = make_bg("plate_03_hr_checkbox.jpg", blur=14, brightness=0.28, tint=(30, 12, 16, 150)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "MARCH 2020 CRISIS TEST  ·  33 DAYS", 72, 48, bg=(239, 68, 68), fg=(255, 255, 255))
    d.text((72, 102), "Down -$136,501. Did Not Sell One Share.", font=load_font(44, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 198, 1208, 558), fill=(15, 18, 28, 245), border=4, radius=20)
    pts2 = [(180, 315), (560, 468), (1050, 260)]
    d.line([pts2[0], pts2[1]], fill=(248, 113, 113), width=9)
    d.line([pts2[1], pts2[2]], fill=(52, 211, 153), width=9)
    labels2 = [
        (pts2[0], "DEC 2019", "$401,473", (248, 250, 252), -68),
        (pts2[1], "MARCH 2020 (-34%)", "$264,972  (-$136,501)", (248, 113, 113), 26),
        (pts2[2], "DEC 2020", "$508,045", (52, 211, 153), -66),
    ]
    for (px, py), top, num, col, dy in labels2:
        d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=col, outline=(10, 10, 14), width=3)
        d.text((px - 72, py + dy), top, font=load_font(19, True), fill=(203, 213, 225))
        d.text((px - 86, py + dy + 26), num, font=load_font(28, True), fill=col)
    finish(im.convert("RGB"), "march_2020_card")

    # --- 10. Full 2010–2026 Compounding Curve Card (Ch 12) ---
    im = make_bg("plate_05_tax_jars.jpg", blur=16, brightness=0.28, tint=(8, 18, 16, 155)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "2010–2026 VERIFIED LEDGER  ·  17 TAX YEARS", 72, 46, bg=(52, 211, 153), fg=(10, 18, 14))
    d.text((72, 98), "$6,460  to  $1,437,170  (Age 24 to 40)", font=load_font(44, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 182, 1208, 560), fill=(12, 19, 30, 246), border=4, radius=20)
    x0, y0, cw, ch_h, mx = 128, 496, 1020, 245, 1600000
    pts = []
    for i, h in enumerate(HIST):
        px = x0 + int((i / (len(HIST) - 1)) * cw)
        py = y0 - int((h["net_worth"] / mx) * ch_h)
        pts.append((px, py))
    # Horizontal grid
    for gv in [500000, 1000000, 1500000]:
        gy = y0 - int((gv / mx) * ch_h)
        d.line([(x0, gy), (x0 + cw, gy)], fill=(39, 51, 69), width=2)
        d.text((x0 - 4, gy - 22), f"${gv/1e6:.1f}M" if gv >= 1000000 else "$500K", font=load_font(16, True), fill=(148, 163, 184))
    d.polygon([(pts[0][0], y0)] + pts + [(pts[-1][0], y0)], fill=(52, 211, 153, 52))
    d.line(pts, fill=(52, 211, 153), width=6)
    for idx in [0, 5, 10, 12, 14, 16]:
        px, py = pts[idx]
        h = HIST[idx]
        col = (248, 113, 113) if h["year"] == 2022 else (251, 191, 36) if h["year"] in (2015, 2024) else (52, 211, 153)
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=col, outline=(10, 10, 14), width=2)
        d.text((px - 22, y0 + 14), str(h["year"]), font=load_font(18, True), fill=(203, 213, 225))
        tag = f"${h['net_worth']/1e6:.2f}M" if h["net_worth"] >= 1000000 else f"${h['net_worth']//1000}K"
        dx = -58 if idx == 16 else -28
        dy = -34 if idx != 12 else -36
        d.text((px + dx, py + dy), tag, font=load_font(20, True), fill=col)
    d.text((130, 202), "57.9% Market Growth ($832,430)  ·  $525,040 You Put In  ·  $79,700 Free Employer Match/Seed", font=load_font(19, True), fill=(203, 213, 225))
    finish(im.convert("RGB"), "compounding_curve_card")

    # --- 11. BMW vs Honda Card (Ch 13) ---
    im = make_bg("plate_01_steakhouse.jpg", blur=14, brightness=0.32, tint=(10, 16, 28, 140)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((637, 0, 643, H), fill=(255, 255, 255))
    # Left tense blue panel
    draw_comic_panel(d, (56, 86, 602, 540), fill=(18, 28, 46, 240), outline=(239, 68, 68), border=4, radius=20)
    d.text((92, 118), "DEREK'S LEASED BMW", font=load_font(24, True), fill=(248, 113, 113))
    d.text((92, 170), "-$1,180 / mo", font=load_font(56, True), fill=(255, 255, 255))
    d.text((92, 248), "× 144 months (2014–2026)", font=load_font(24, False), fill=(203, 213, 225))
    d.line([(92, 300), (566, 300)], fill=(71, 85, 105), width=2)
    d.text((92, 326), "CASH GONE FOREVER", font=load_font(20, True), fill=(248, 113, 113))
    d.text((92, 360), "$169,920", font=load_font(64, True), fill=(248, 113, 113))
    d.text((92, 452), "Equity owned after 12 yrs:  $0", font=load_font(23, True), fill=(252, 165, 165))
    # Right warm emerald panel
    draw_comic_panel(d, (678, 86, 1224, 540), fill=(12, 26, 22, 242), outline=(52, 211, 153), border=4, radius=20)
    d.text((714, 118), "IF $1,180/MO INVESTED INSTEAD", font=load_font(23, True), fill=(52, 211, 153))
    rows_bmw = [
        ("12 years @ 7%", "$266,687"),
        ("12 years @ 10%", "$328,915"),
        ("20 years @ 8%", "$699,678"),
        ("30 years @ 8%", "$1,770,348"),
    ]
    ry = 186
    for lbl, val in rows_bmw:
        d.text((714, ry), lbl, font=load_font(26, False), fill=(226, 232, 240))
        d.text((980, ry - 4), val, font=load_font(34, True), fill=(52, 211, 153) if "30" not in lbl else (251, 191, 36))
        d.line([(714, ry + 54), (1186, ry + 54)], fill=(45, 72, 62), width=2)
        ry += 82
    finish(im.convert("RGB"), "bmw_vs_honda_card")

    # --- 12. Valet Climax Card (Ch 14) ---
    im = make_bg("plate_01_steakhouse.jpg", blur=14, brightness=0.30, tint=(14, 18, 30, 145)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "FRIDAY 8:45 PM  ·  OUTSIDE THE STEAKHOUSE", 72, 48, bg=(251, 191, 36))
    draw_comic_panel(d, (72, 168, 608, 492), fill=(24, 22, 34, 240), outline=(239, 68, 68), border=4, radius=20)
    d.text((108, 204), "DEREK'S LOCK SCREEN", font=load_font(20, True), fill=(248, 113, 113))
    d.rounded_rectangle((108, 260, 572, 378), radius=14, fill=(69, 10, 10), outline=(239, 68, 68), width=3)
    d.text((132, 282), "BMW Financial Services", font=load_font(23, True), fill=(254, 202, 202))
    d.text((132, 322), "Auto-Draft Scheduled: -$1,180.00", font=load_font(25, True), fill=(255, 255, 255))
    d.text((108, 412), '"What are you even saving for?"', font=load_font(24, False), fill=(203, 213, 225))

    draw_comic_panel(d, (672, 168, 1208, 492), fill=(11, 27, 22, 244), outline=(52, 211, 153), border=4, radius=20)
    d.text((708, 204), "MARCUS  ·  2014 HONDA CIVIC ($0 OWED)", font=load_font(20, True), fill=(52, 211, 153))
    d.text((708, 294), '"My own time."', font=load_font(62, True), fill=(251, 191, 36))
    d.text((708, 410), "Three quiet words. Zero arrogance.", font=load_font(24, False), fill=(167, 243, 208))
    finish(im.convert("RGB"), "valet_climax_card")

    # --- 13. Quiet Math Summary Card (Ch 15) ---
    im = make_bg("plate_05_tax_jars.jpg", blur=16, brightness=0.26, tint=(8, 14, 20, 165)).convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_kicker(d, "VERIFIED ASSUMPTIONS  ·  2010–2026", 72, 46, bg=(52, 211, 153), fg=(10, 18, 14))
    d.text((72, 98), "The Quiet Math (100% IRS-Compliant)", font=load_font(44, True), fill=(248, 250, 252))
    draw_comic_panel(d, (72, 180, 1208, 560), fill=(13, 20, 32, 246), border=4, radius=20)
    bullets = [
        ("Timeline & Career", "17 tax years (2010–2026) · Ages 24–40 · $44,000 to $128,000 salary"),
        ("401(k) Rule", "Auto-escalated 6% to IRS cap ($24,500 in 2026) · 5% max match"),
        ("Roth IRA Rule", "Maxed every year 2013–2026 ($7,500 in 2026 · under $153K phase-out)"),
        ("HSA Vault Rule", "Invested S&P 500 · $500 seed counted in cap ($4,400 in 2026)"),
        ("No Car Payment", "Cash 2014 Civic · $300/mo to $1,400/mo wired to Brokerage"),
        ("Return & Total", "12.3% nominal cycle CAGR (7% real benchmark) = $1,437,170"),
    ]
    by = 212
    for k, v in bullets:
        d.text((112, by), k, font=load_font(23, True), fill=(251, 191, 36))
        d.text((356, by), v, font=load_font(23, False), fill=(241, 245, 249))
        if k != "Return & Total":
            d.line([(112, by + 44), (1168, by + 44)], fill=(39, 51, 69), width=2)
        by += 56
    finish(im.convert("RGB"), "quiet_math_summary_card")

    # --- 14. Final Kitchen Lamp Card (Ch 16) ---
    im = ImageEnhance.Brightness(p2).enhance(0.55)
    im = Image.alpha_composite(im.convert("RGBA"), Image.new("RGBA", (W, H), (22, 16, 8, 95))).convert("RGB")
    base = im.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    draw_comic_panel(od, (190, 178, 1090, 466), fill=(15, 20, 28, 224), outline=(251, 191, 36), border=4, radius=22)
    od.text((254, 228), "THE WEALTH DESK", font=load_font(24, True), fill=(52, 211, 153))
    od.multiline_text((254, 282), "Real wealth sounds like a quiet kitchen lamp,\na car that owes nobody a dime,\nand Monday morning belonging to you.", font=load_font(31, True), fill=(248, 250, 252), spacing=14)
    out_final = Image.alpha_composite(base, ov).convert("RGB")
    finish(out_final, "final_kitchen_card")

    print(f"\nGenerated {len(list(SCENES.glob('*.jpg')))} scene frames in {SCENES}")

if __name__ == "__main__":
    build_all()
