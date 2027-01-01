#!/usr/bin/env python3
"""Verify exact financial math for The Wealth Desk — Short 04:
'How $500/mo Turns Into $1 Million (The Real Timeline)'

Simulates $500/mo invested at 8.0% avg. annual return, compounded monthly,
recording exact month/year when balance crosses every major milestone
($100K, $250K, $500K, $750K, $1,000,000) and each $100K increment duration!

All spoken figures, 3D tower heights, HUD counters, and upload pack use finance_data.json.
"""

import json
from pathlib import Path


def main() -> None:
    pmt = 500.0
    annual_rate = 0.08
    r = annual_rate / 12.0

    bal = 0.0
    contributed = 0.0
    targets = [100_000, 200_000, 300_000, 400_000, 500_000, 600_000, 700_000, 750_000, 800_000, 900_000, 1_000_000]
    hit = {}

    month = 0
    while len(hit) < len(targets) and month < 1200:
        month += 1
        bal = bal * (1.0 + r) + pmt
        contributed += pmt
        for t in targets:
            if t not in hit and bal >= t:
                yrs = month / 12.0
                hit[t] = {
                    "milestone": t,
                    "month": month,
                    "years_exact": round(yrs, 2),
                    "years_floor": month // 12,
                    "rem_months": month % 12,
                    "balance": round(bal, 2),
                    "contributed": round(contributed, 2),
                    "gains": round(bal - contributed, 2),
                    "gains_pct": round(((bal - contributed) / bal) * 100.0, 1),
                }

    # Build clean speed-up comparison for $100K increments
    increments = []
    prev_m = 0
    for t in [100_000, 200_000, 300_000, 400_000, 500_000, 600_000, 700_000, 800_000, 900_000, 1_000_000]:
        dm = hit[t]["month"] - prev_m
        increments.append({
            "label": f"${t // 1000}K" if t < 1_000_000 else "$1M",
            "delta_months": dm,
            "delta_years": round(dm / 12.0, 2),
            "cumulative_years": hit[t]["years_exact"],
        })
        prev_m = hit[t]["month"]

    # Also compute key "if you contribute $1,000/mo instead" comparison
    b2, m2 = 0.0, 0
    while b2 < 1_000_000 and m2 < 1200:
        m2 += 1
        b2 = b2 * (1.0 + r) + 1000.0

    # Key 5 featured milestones for the 3D Golden Ascent staircase
    featured_keys = [100_000, 250_000, 500_000, 750_000, 1_000_000]
    featured = []
    for k in featured_keys:
        if k == 250_000:
            # Find exact 250K month
            tb, tm, tc = 0.0, 0, 0.0
            while tb < 250_000:
                tm += 1
                tb = tb * (1.0 + r) + pmt
                tc += pmt
            featured.append({
                "milestone": 250_000,
                "label": "$250K",
                "month": tm,
                "years_exact": round(tm / 12.0, 2),
                "years_floor": tm // 12,
                "rem_months": tm % 12,
                "contributed": round(tc, 2),
                "gains": round(tb - tc, 2),
            })
        else:
            d = hit[k]
            featured.append({
                "milestone": k,
                "label": "$1M" if k == 1_000_000 else f"${k // 1000}K",
                "month": d["month"],
                "years_exact": d["years_exact"],
                "years_floor": d["years_floor"],
                "rem_months": d["rem_months"],
                "contributed": d["contributed"],
                "gains": d["gains"],
            })

    m1m = hit[1_000_000]
    data = {
        "episode": "Short 04",
        "title": "How $500/mo Turns Into $1 Million (The Real Timeline)",
        "monthly_contribution": pmt,
        "annual_return_pct": 8.0,
        "compounding": "monthly",
        "featured_milestones": featured,
        "increments_100k": increments,
        "at_1m": m1m,
        "double_to_1000_mo_years": round(m2 / 12.0, 2),
        "first_100k_years": hit[100_000]["years_exact"],
        "last_100k_years": increments[-1]["delta_years"],
        "last_500k_years": round((hit[1_000_000]["month"] - hit[500_000]["month"]) / 12.0, 2),
        "first_500k_years": hit[500_000]["years_exact"],
        "disclaimer": "Hypothetical 8% nominal annual return compounded monthly with consistent $500/mo contributions; returns are not guaranteed and exclude taxes/inflation. Educational only, not financial advice.",
    }

    out = Path(__file__).parent / "finance_data.json"
    out.write_text(json.dumps(data, indent=2) + "\n")

    print("=== SHORT 04 VERIFIED MILESTONES ($500/mo @ 8% monthly) ===")
    for f in featured:
        print(f"  {f['label']:>5s}: {f['years_exact']:5.2f} yrs ({f['years_floor']}y {f['rem_months']}m) | Put in: ${f['contributed']:,.0f} | Gains: ${f['gains']:,.0f}")
    print(f"\nFirst $100K: {data['first_100k_years']:.2f} yrs | Last $100K ($900K->$1M): {data['last_100k_years']:.2f} yrs!")
    print(f"First $500K: {data['first_500k_years']:.2f} yrs | Second $500K ($500K->$1M): {data['last_500k_years']:.2f} yrs!")
    print(f"At $1M: total put in = ${m1m['contributed']:,.0f}, pure compounding gains = ${m1m['gains']:,.0f} ({m1m['gains_pct']}%)")
    print(f"If you invest $1,000/mo instead: {data['double_to_1000_mo_years']:.2f} yrs to $1M!")
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
