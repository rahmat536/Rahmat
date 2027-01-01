#!/usr/bin/env python3
"""Verify exact financial math for The Wealth Desk — Short 03:
'22% Credit Card vs 8% Index Fund (The 6% Rule)'

Compares a $10,000 balance compounded monthly over 1, 5, and 10 years
across:
  - 22.0% APR Credit Card (unpaid balance / effective cost of carrying debt)
  - 8.0% Avg. Annual Return S&P 500 / Index Fund
  - 3.5% Fixed Mortgage benchmark (for The 6% Rule!)

All spoken figures, HUD battle meters, and 3D tower heights come from finance_data.json.
"""

import json
import math
from pathlib import Path


def compound_monthly(principal: float, annual_rate: float, years: int) -> float:
    r = annual_rate / 12.0
    return principal * ((1.0 + r) ** (years * 12))


def main() -> None:
    p = 10_000.0
    cc_apr = 0.22
    mkt_ret = 0.08
    mtg_apr = 0.035

    horizons = {}
    for yr in (1, 3, 5, 10):
        cc = compound_monthly(p, cc_apr, yr)
        mkt = compound_monthly(p, mkt_ret, yr)
        mtg = compound_monthly(p, mtg_apr, yr)
        horizons[f"{yr}y"] = {
            "years": yr,
            "credit_card_22pct": round(cc, 2),
            "index_fund_8pct": round(mkt, 2),
            "mortgage_3_5pct": round(mtg, 2),
            "cc_minus_market_gap": round(cc - mkt, 2),
        }

    # Exact Rule of 72 check vs exact monthly compounding doubling time
    exact_double_cc = math.log(2) / (12 * math.log(1 + cc_apr / 12))
    exact_double_mkt = math.log(2) / (12 * math.log(1 + mkt_ret / 12))

    # Effective APY when APR compounds monthly
    cc_apy = ((1 + cc_apr / 12) ** 12 - 1) * 100
    mkt_apy = ((1 + mkt_ret / 12) - 1)  # note: 8% compounded monthly
    mkt_apy = ((1 + mkt_ret / 12) ** 12 - 1) * 100

    # Net immediate guaranteed spread (22% - 8%)
    net_spread_pct = (cc_apr - mkt_ret) * 100

    data = {
        "episode": "Short 03",
        "title": "22% Credit Card vs 8% Index Fund — NOT EVEN CLOSE!",
        "principal": p,
        "rates": {
            "credit_card_apr_pct": 22.0,
            "credit_card_effective_apy_pct": round(cc_apy, 2),
            "index_fund_annual_pct": 8.0,
            "index_fund_effective_apy_pct": round(mkt_apy, 2),
            "mortgage_apr_pct": 3.5,
            "guaranteed_spread_pct": round(net_spread_pct, 1),
            "rule_threshold_pct": 6.0,
        },
        "doubling_time_years": {
            "credit_card_22pct": round(exact_double_cc, 2),
            "index_fund_8pct": round(exact_double_mkt, 2),
        },
        "horizons_10k_compounded_monthly": horizons,
        "summary_callouts": {
            "5y_cc": f"${horizons['5y']['credit_card_22pct']:,.0f}",
            "5y_mkt": f"${horizons['5y']['index_fund_8pct']:,.0f}",
            "5y_mtg": f"${horizons['5y']['mortgage_3_5pct']:,.0f}",
            "5y_gap": f"${horizons['5y']['cc_minus_market_gap']:,.0f}",
            "10y_cc": f"${horizons['10y']['credit_card_22pct']:,.0f}",
            "10y_mkt": f"${horizons['10y']['index_fund_8pct']:,.0f}",
            "10y_mtg": f"${horizons['10y']['mortgage_3_5pct']:,.0f}",
            "10y_gap": f"${horizons['10y']['cc_minus_market_gap']:,.0f}",
            "cc_double_yrs": f"{exact_double_cc:.1f}",
            "mkt_double_yrs": f"{exact_double_mkt:.1f}",
        },
        "disclaimer": "Illustrative compounding on $10,000 assuming monthly compounding and no payments/withdrawals; 8% market returns are hypothetical long-term averages, not guaranteed. Educational only, not financial advice.",
    }

    out = Path(__file__).parent / "finance_data.json"
    out.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data["summary_callouts"], indent=2))
    print(f"\nEffective APYs: CC={cc_apy:.2f}%, Market={mkt_apy:.2f}%")
    print(f"5y gap: ${horizons['5y']['cc_minus_market_gap']:,.2f}")
    print(f"10y gap: ${horizons['10y']['cc_minus_market_gap']:,.2f}")
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
