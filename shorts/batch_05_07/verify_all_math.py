#!/usr/bin/env python3
"""Verify exact financial math for The Wealth Desk 3-Short Batch:
  - Short 05 (Trading Math): The 50% Loss Trap (Asymmetry of Losses)
  - Short 06 (Money Flow): Where Every $1,000 Goes (Poor vs Middle vs Wealthy)
  - Short 07 (Exponential Growth): Penny Doubled Every Day for 30 Days vs $1M Cash
"""

import json
from pathlib import Path

BASE = Path(__file__).parent


def verify_short05():
    start = 10_000.0
    table = []
    for loss_pct in (10, 20, 30, 50, 75, 90):
        after = start * (1.0 - loss_pct / 100.0)
        gain_needed_pct = ((start / after) - 1.0) * 100.0
        table.append({
            "loss_pct": loss_pct,
            "remaining_on_10k": round(after, 2),
            "gain_needed_pct": round(gain_needed_pct, 1),
        })
    # Also check classic myth: lose 50%, gain 50%
    myth_after = start * 0.50 * 1.50  # $7,500 (-25%!)
    data = {
        "episode": "Short 05",
        "title": "The 50% Loss Trap — Why Losing 50% Needs +100% Just to Break Even #shorts",
        "starting_portfolio": start,
        "lose_50_then_gain_50": {
            "after_drop_50": 5000.0,
            "after_gain_50": myth_after,
            "still_down_pct": round((1.0 - myth_after / start) * 100.0, 1),
            "still_down_dollars": round(start - myth_after, 2),
        },
        "asymmetry_table": table,
        "disclaimer": "Pure mathematical illustration of percentage asymmetry; excludes taxes, fees, and dividends. Educational only, not financial or trading advice.",
    }
    (BASE / "short05" / "finance_data.json").write_text(json.dumps(data, indent=2) + "\n")
    print("=== SHORT 05 (50% LOSS TRAP) ===")
    print(f"  $10K -50% = $5,000; +50% = ${myth_after:,.0f} (still down {data['lose_50_then_gain_50']['still_down_pct']}%)")
    for r in table:
        print(f"  -{r['loss_pct']}% (${r['remaining_on_10k']:,.0f}) -> needs +{r['gain_needed_pct']}% to break even")


def verify_short06():
    # Monthly $1,000 incremental money flow comparison (investing portion @ 8% over 20y)
    def fv_monthly(pmt, annual_rate, years):
        r = annual_rate / 12.0
        n = years * 12
        return pmt * (((1.0 + r) ** n - 1.0) / r)

    buckets = {
        "poor_pattern": {"needs_consumables": 800, "high_interest_debt": 200, "assets_invested": 0},
        "middle_class_pattern": {"fixed_bills_upgrades": 650, "car_lifestyle_loans": 250, "assets_invested": 100},
        "wealthy_pattern": {"assets_invested_first": 400, "essential_living": 450, "guilt_free_fun": 150},
    }
    comp_20y = {
        "poor_pattern": round(fv_monthly(0, 0.08, 20), 2),
        "middle_class_pattern": round(fv_monthly(100, 0.08, 20), 2),
        "wealthy_pattern": round(fv_monthly(400, 0.08, 20), 2),
    }
    comp_30y = {
        "poor_pattern": round(fv_monthly(0, 0.08, 30), 2),
        "middle_class_pattern": round(fv_monthly(100, 0.08, 30), 2),
        "wealthy_pattern": round(fv_monthly(400, 0.08, 30), 2),
    }
    data = {
        "episode": "Short 06",
        "title": "Where Every $1,000 Goes: Poor vs Middle Class vs Wealthy Money Flow #shorts",
        "monthly_slice": 1000,
        "buckets": buckets,
        "invested_growth_8pct_monthly": {
            "20y": comp_20y,
            "30y": comp_30y,
            "gap_wealthy_vs_middle_20y": round(comp_20y["wealthy_pattern"] - comp_20y["middle_class_pattern"], 2),
            "gap_wealthy_vs_middle_30y": round(comp_30y["wealthy_pattern"] - comp_30y["middle_class_pattern"], 2),
        },
        "disclaimer": "Illustrative cash-flow frameworks (not a judgment of real-world income constraints) assuming hypothetical 8% avg. annual return compounded monthly. Educational only, not financial advice.",
    }
    (BASE / "short06" / "finance_data.json").write_text(json.dumps(data, indent=2) + "\n")
    print("\n=== SHORT 06 (MONEY FLOW PER $1,000) ===")
    print(f"  20y @ 8%: $0 -> $0 | $100/mo -> ${comp_20y['middle_class_pattern']:,.0f} | $400/mo -> ${comp_20y['wealthy_pattern']:,.0f}")
    print(f"  30y @ 8%: $100/mo -> ${comp_30y['middle_class_pattern']:,.0f} | $400/mo -> ${comp_30y['wealthy_pattern']:,.0f}")


def verify_short07():
    # Classic compounding penny doubled daily for 30 days: Day d value = $0.01 * 2^(d-1)
    days = []
    for d in range(1, 31):
        val = 0.01 * (2 ** (d - 1))
        days.append({"day": d, "value": round(val, 2)})
    key_days = {str(d["day"]): d["value"] for d in days if d["day"] in (1, 10, 15, 20, 25, 27, 28, 29, 30)}
    day30 = days[-1]["value"]
    data = {
        "episode": "Short 07",
        "title": "The Penny That Doubles Every Day ($1M Today vs Day 30 = $5.37M) #shorts",
        "lump_sum_offer": 1_000_000.0,
        "key_days": key_days,
        "day30_value": day30,
        "beats_1m_by": round(day30 - 1_000_000.0, 2),
        "days_full": days,
        "disclaimer": "Pure mathematical illustration of exponential doubling (0.01 × 2^(day-1)) — not an investment product or guaranteed return. Educational only, not financial advice.",
    }
    (BASE / "short07" / "finance_data.json").write_text(json.dumps(data, indent=2) + "\n")
    print("\n=== SHORT 07 (PENNY DOUBLED 30 DAYS) ===")
    for k, v in key_days.items():
        print(f"  Day {k:>2s}: ${v:,.2f}")
    print(f"  Beats $1M cash by: ${day30 - 1_000_000:,.2f}")


if __name__ == "__main__":
    verify_short05()
    verify_short06()
    verify_short07()
