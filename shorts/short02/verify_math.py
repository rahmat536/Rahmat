#!/usr/bin/env python3
"""Verify every dollar figure for The Wealth Desk — Short 02 (The 50% Raise Rule).

Matches Ep. 02 continuity:
  - Raise: +$3,000/month ($36,000/yr after-tax or gross-adjusted raise pool)
  - Lifestyle Creep Path: -$1,200 apartment upgrade, -$750 car payment, -$550 dining/upgrades
    -> $2,500 spent, only $500/mo invested
  - 50% Raise Rule Path: $1,500/mo guilt-free lifestyle upgrade + $1,500/mo auto-invested
  - Return assumption: 8% nominal annual return, compounded monthly (beginning-of-month auto-invest, annuity due)
"""
import json
from pathlib import Path


def fv_monthly(pmt: float, annual_rate: float, years: int) -> float:
    r = annual_rate / 12.0
    n = years * 12
    # Annuity due: invest on payday (start of each month), matching Ep. 02 exact math
    return pmt * (((1.0 + r) ** n - 1.0) / r) * (1.0 + r)


def main() -> None:
    raise_monthly = 3000.0
    annual_rate = 0.08

    # Lifestyle creep leaks
    leaks = {
        "rent_upgrade": 1200.0,
        "car_upgrade": 750.0,
        "dining_upgrades": 550.0,
    }
    creep_spent = sum(leaks.values())
    creep_invested = raise_monthly - creep_spent

    # 50% Raise Rule split
    rule_fun = raise_monthly * 0.5
    rule_invested = raise_monthly * 0.5

    assert abs(creep_spent - 2500.0) < 1e-6, creep_spent
    assert abs(creep_invested - 500.0) < 1e-6, creep_invested
    assert abs(rule_fun - 1500.0) < 1e-6
    assert abs(rule_invested - 1500.0) < 1e-6

    horizons = {}
    for y in (10, 15, 20, 25, 30):
        creep_fv = fv_monthly(creep_invested, annual_rate, y)
        rule_fv = fv_monthly(rule_invested, annual_rate, y)
        creep_in = creep_invested * y * 12
        rule_in = rule_invested * y * 12
        horizons[f"{y}y"] = {
            "years": y,
            "creep_invested_total": round(creep_in, 2),
            "creep_fv": round(creep_fv, 2),
            "creep_fv_round": round(creep_fv),
            "rule_invested_total": round(rule_in, 2),
            "rule_fv": round(rule_fv, 2),
            "rule_fv_round": round(rule_fv),
            "gap": round(rule_fv - creep_fv, 2),
            "gap_round": round(rule_fv - creep_fv),
            "rule_growth_only": round(rule_fv - rule_in, 2),
            "rule_growth_pct": round(((rule_fv - rule_in) / rule_fv) * 100.0, 1),
        }

    # Year-by-year curve for animated HUD chart (0..25)
    curve = []
    for y in range(0, 26):
        curve.append({
            "year": y,
            "creep_fv": round(fv_monthly(creep_invested, annual_rate, y), 2) if y > 0 else 0.0,
            "rule_fv": round(fv_monthly(rule_invested, annual_rate, y), 2) if y > 0 else 0.0,
            "rule_contrib": round(rule_invested * y * 12, 2),
        })

    # Verify against Ep. 02 exact numbers ($889,420.83 / $1,436,049.86)
    h20 = horizons["20y"]
    h25 = horizons["25y"]
    print(f"20y Creep ($500/mo): ${h20['creep_fv']:,.2f} | Rule ($1,500/mo): ${h20['rule_fv']:,.2f} | Gap: ${h20['gap']:,.2f}")
    print(f"25y Creep ($500/mo): ${h25['creep_fv']:,.2f} | Rule ($1,500/mo): ${h25['rule_fv']:,.2f} | Gap: ${h25['gap']:,.2f}")
    print(f"25y Rule Contributed: ${h25['rule_invested_total']:,.2f} | Pure Growth: ${h25['rule_growth_only']:,.2f} ({h25['rule_growth_pct']}%)")
    print(f"Cost of $2,500/mo creep at 25y vs investing all $3,000: ${fv_monthly(3000, annual_rate, 25):,.2f}")

    # Double check formula consistency with Ep. 02 email
    assert round(h20["rule_fv"]) == 889421, f"Expected 889421, got {round(h20['rule_fv'])}"
    assert round(h25["rule_fv"]) == 1436050, f"Expected 1436050, got {round(h25['rule_fv'])}"
    assert round(h25["gap"]) == 957367, f"Expected 957367, got {round(h25['gap'])}"

    data = {
        "episode": "Short 02",
        "title": "Got a $3,000 Raise? Do THIS Before Spending a Dollar",
        "raise_monthly": raise_monthly,
        "raise_annual": raise_monthly * 12,
        "annual_rate": annual_rate,
        "compounding": "monthly_end_of_period",
        "creep_path": {
            "leaks": leaks,
            "spent_monthly": creep_spent,
            "invested_monthly": creep_invested,
            "spent_pct": round(creep_spent / raise_monthly * 100.0, 1),
        },
        "rule_50_path": {
            "fun_monthly": rule_fun,
            "invested_monthly": rule_invested,
            "split_pct": 50.0,
        },
        "horizons": horizons,
        "curve_0_25": curve,
        "ratio_rule_to_creep": round(rule_invested / creep_invested, 2),
        "all_3k_fv_25y": round(fv_monthly(3000.0, annual_rate, 25), 2),
    }

    out_path = Path(__file__).parent / "finance_data.json"
    out_path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Wrote verified math -> {out_path}")


if __name__ == "__main__":
    main()
