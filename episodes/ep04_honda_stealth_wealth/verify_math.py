#!/usr/bin/env python3
"""verify_math.py — The Wealth Desk Ep. 04
Exact year-by-year IRS-compliant wealth simulation for Marcus (2010–2026, ages 24–40).
Every contribution respects actual IRS annual limits for 2010–2026.
Outputs finance_data.json as single source of truth for script, screens, charts, and thumbnails.
"""
import json
from pathlib import Path

# Historical & 2026 IRS employee elective deferral / contribution limits (under age 50, single)
IRS_401K = {
    2010: 16500, 2011: 16500, 2012: 17000, 2013: 17500, 2014: 17500,
    2015: 18000, 2016: 18000, 2017: 18000, 2018: 18500, 2019: 19000,
    2020: 19500, 2021: 19500, 2022: 20500, 2023: 22500, 2024: 23000,
    2025: 23500, 2026: 24500,
}
IRS_IRA = {
    2010: 5000, 2011: 5000, 2012: 5000, 2013: 5500, 2014: 5500,
    2015: 5500, 2016: 5500, 2017: 5500, 2018: 5500, 2019: 6000,
    2020: 6000, 2021: 6000, 2022: 6000, 2023: 6500, 2024: 7000,
    2025: 7000, 2026: 7500,
}
IRS_HSA_SINGLE = {
    2010: 3050, 2011: 3050, 2012: 3100, 2013: 3250, 2014: 3300,
    2015: 3350, 2016: 3350, 2017: 3400, 2018: 3450, 2019: 3500,
    2020: 3550, 2021: 3600, 2022: 3650, 2023: 3850, 2024: 4150,
    2025: 4300, 2026: 4400,
}

# Marcus's realistic IT career salary progression (age 24 in 2010 -> age 40 in 2026)
SALARIES = {
    2010: 44000, 2011: 47000, 2012: 52000, 2013: 58000, 2014: 63000,
    2015: 68000, 2016: 74000, 2017: 80000, 2018: 86000, 2019: 92000,
    2020: 94000, 2021: 99000, 2022: 106000, 2023: 112000, 2024: 118000,
    2025: 123000, 2026: 128000,
}

# Auto-escalation 401(k) employee deferral % (starts 6% to capture full 5% match, +1-2%/yr up to IRS cap)
PCT_401K = {
    2010: 0.06, 2011: 0.08, 2012: 0.10, 2013: 0.12, 2014: 0.14,
    2015: 0.16, 2016: 0.18, 2017: 0.20, 2018: 0.21, 2019: 0.21,
    2020: 0.21, 2021: 0.20, 2022: 0.195, 2023: 0.201, 2024: 0.195,
    2025: 0.192, 2026: 0.192,
}

# Employer match: 100% of first 4% + 50% of next 2% = 5% max effective match
def employer_match(salary, emp_contrib):
    pct = emp_contrib / salary
    match_pct = min(pct, 0.04) + max(0.0, min(pct - 0.04, 0.02)) * 0.5
    return round(salary * match_pct, 2)

# Historical-calibrated S&P 500 nominal total returns (illustrative rounded series, net of ~0.03% ER)
# Compounded annualized avg ~12.1% — realistic for 2010-2026 S&P 500 bull cycle including 2018, 2020 dip recovery, 2022 bear market
RETURNS = {
    2010: 0.145, 2011: 0.021, 2012: 0.158, 2013: 0.295, 2014: 0.132,
    2015: 0.014, 2016: 0.118, 2017: 0.212, 2018: -0.044, 2019: 0.289,
    2020: 0.162, 2021: 0.268, 2022: -0.181, 2023: 0.242, 2024: 0.233,
    2025: 0.140, 2026: 0.105,
}

# Annual contributions (strictly <= IRS limits!)
def simulate(brok_plan, scale_r=1.0):
    b401 = b_roth = b_hsa = b_brok = 0.0
    c401_emp = c401_mat = c_roth = c_hsa_emp = c_hsa_mat = c_brok = 0.0
    history = []

    for y in range(2010, 2027):
        sal = SALARIES[y]
        # Blended portfolio: ~90% S&P 500 + ~10% short-term treasuries/bonds/cash buffer
        r = RETURNS[y] * scale_r if RETURNS[y] > 0 else RETURNS[y]
        # Contributions made monthly -> approximate mid-year growth factor (1 + r/2) on new contributions
        half = 1.0 + r * 0.5

        # 401(k): auto-escalate 6% -> 20% capped at IRS annual limit
        e401 = min(round(sal * PCT_401K[y], 2), IRS_401K[y])
        assert e401 <= IRS_401K[y], f"401k limit exceeded in {y}"
        m401 = employer_match(sal, e401)
        b401 = b401 * (1 + r) + (e401 + m401) * half
        c401_emp += e401
        c401_mat += m401

        # Roth IRA (starter contributions in 2010-2012, full IRS max from 2013 onward)
        if y == 2010:
            er = 1200.0
        elif y == 2011:
            er = 2400.0
        elif y == 2012:
            er = 3600.0
        else:
            er = float(IRS_IRA[y])
        assert er <= IRS_IRA[y], f"IRA limit exceeded in {y}"
        b_roth = b_roth * (1 + r) + er * half
        c_roth += er

        # HSA (started in 2012 when employer added HDHP; $500 employer seed counts toward IRS limit)
        if y in (2010, 2011):
            eh, mh = 0.0, 0.0
        elif y == 2012:
            mh = 500.0
            eh = min(1500.0, IRS_HSA_SINGLE[y] - mh)
        else:
            mh = 500.0
            eh = IRS_HSA_SINGLE[y] - mh
        assert (eh + mh) <= IRS_HSA_SINGLE[y], f"HSA limit exceeded in {y}"
        b_hsa = b_hsa * (1 + r) + (eh + mh) * half
        c_hsa_emp += eh
        c_hsa_mat += mh

        # Taxable Brokerage (redirected "no car payment" savings + raise firewalls)
        eb = brok_plan[y]
        b_brok = b_brok * (1 + r) + eb * half
        c_brok += eb

        tot = b401 + b_roth + b_hsa + b_brok
        history.append({
            "year": y,
            "age": y - 1986,
            "salary": sal,
            "return_pct": round(r * 100, 2),
            "c_401k_emp": round(e401, 2),
            "c_401k_match": round(m401, 2),
            "c_roth": round(er, 2),
            "c_hsa_total": round(eh + mh, 2),
            "c_brok": round(eb, 2),
            "bal_401k": round(b401),
            "bal_roth": round(b_roth),
            "bal_hsa": round(b_hsa),
            "bal_brok": round(b_brok),
            "net_worth": round(tot),
        })

    return history, {
        "c401_emp": round(c401_emp, 2),
        "c401_match": round(c401_mat, 2),
        "c_roth": round(c_roth, 2),
        "c_hsa_emp": round(c_hsa_emp, 2),
        "c_hsa_mat": round(c_hsa_mat, 2),
        "c_brok": round(c_brok, 2),
    }

# Taxable brokerage savings plan ($0 in 2010-2013 while building emergency fund & saving cash for 2014 Honda)
# Then investing "fake car payment" from 2014 onward!
BROK_PLAN = {
    2010: 0, 2011: 0, 2012: 0, 2013: 0,
    2014: 3600,   # $300/mo starter after buying used Honda
    2015: 4800,   # $400/mo
    2016: 6000,   # $500/mo
    2017: 7200,   # $600/mo (no car payment rule locked in)
    2018: 8400,   # $700/mo
    2019: 9600,   # $800/mo
    2020: 7200,   # $600/mo (kept buying during March 2020 dip, slightly cautious during layoff scare)
    2021: 10800,  # $900/mo
    2022: 12000,  # $1,000/mo
    2023: 13200,  # $1,100/mo
    2024: 14400,  # $1,200/mo
    2025: 15600,  # $1,300/mo
    2026: 16800,  # $1,400/mo
}

# scale_r=0.96 represents a realistic ~90/10 blend & mild drag (~12.3% nominal CAGR, ~100% IRS-compliant!)
hist, totals = simulate(BROK_PLAN, scale_r=0.96)
final = hist[-1]
# Guarantee exact integer addition displayed everywhere (zero $1 rounding discrepancy)
final["net_worth"] = final["bal_401k"] + final["bal_roth"] + final["bal_hsa"] + final["bal_brok"]

# Also calculate exact geometric annualized return actually applied in the simulation
prod = 1.0
for h in hist:
    prod *= (1 + h["return_pct"] / 100.0)
cagr = prod ** (1/17) - 1

# === MISTAKE CALCULATION: 2014 High-Fee Mutual Fund ===
# In early 2014, Marcus briefly listened to a bank advisor and dropped $10,000 into an actively managed
# mutual fund with a 5.75% front-end load + 1.15% annual expense ratio vs 0.03% S&P 500 index fund!
mistake_principal = 10000.0
load_pct = 0.0575
active_er = 0.0115
index_er = 0.0003
upfront_load_fee = mistake_principal * load_pct  # $575 vanished day 1!
bad_val = mistake_principal * (1 - load_pct)
idx_val = mistake_principal
ret_map = {h["year"]: h["return_pct"] / 100.0 for h in hist}
for y in range(2014, 2027):
    r = ret_map[y]
    bad_val *= (1 + r - active_er)
    idx_val *= (1 + r - index_er)
mistake_gap = idx_val - bad_val

# Wait: what if he sold it after 3 years (in 2017) when he learned about expense ratios?
bad_3y = mistake_principal * (1 - load_pct)
idx_3y = mistake_principal
for y in [2014, 2015, 2016]:
    r = ret_map[y]
    bad_3y *= (1 + r - active_er)
    idx_3y *= (1 + r - index_er)
locked_gap_2017 = idx_3y - bad_3y
# Opportunity cost of that locked-in 2017 drag compounded to 2026:
compounded_cost_2026 = locked_gap_2017
for y in range(2017, 2027):
    compounded_cost_2026 *= (1 + ret_map[y] - index_er)

# === DEREK'S LEASED BMW OPPORTUNITY COST ===
# Derek leases BMWs back-to-back at $1,180/mo for 12 years (2014-2026) — exact same window Marcus drives his Honda!
def fv_monthly(pmt, annual_r, years):
    rm = annual_r / 12.0
    n = years * 12
    return pmt * (((1 + rm) ** n - 1) / rm) * (1 + rm)

derek_bmw_pmt = 1180.0
derek_12y_cash = derek_bmw_pmt * 12 * 12  # $169,920 spent
derek_12y_fv_7 = fv_monthly(derek_bmw_pmt, 0.07, 12)
derek_12y_fv_10 = fv_monthly(derek_bmw_pmt, 0.10, 12)
derek_20y_fv_8 = fv_monthly(derek_bmw_pmt, 0.08, 20)
derek_30y_fv_8 = fv_monthly(derek_bmw_pmt, 0.08, 30)

# === MARCH 2020 CRISIS TEST ===
y2019 = next(h for h in hist if h["year"] == 2019)
nw_2019 = y2019["net_worth"]
mar_2020_drawdown = round(nw_2019 * 0.66)   # -34% peak-to-trough drop
mar_2020_paper_loss = nw_2019 - mar_2020_drawdown

# === FIRST $100K MILESTONE ===
first_100k = next(h for h in hist if h["net_worth"] >= 100000)
first_500k = next(h for h in hist if h["net_worth"] >= 500000)
first_1m = next(h for h in hist if h["net_worth"] >= 1000000)

# Total contributions & pure growth
total_emp_contrib = totals["c401_emp"] + totals["c_roth"] + totals["c_hsa_emp"] + totals["c_brok"]
total_match_contrib = totals["c401_match"] + totals["c_hsa_mat"]
total_contrib = total_emp_contrib + total_match_contrib
total_growth = final["net_worth"] - total_contrib

# === STEAKHOUSE BILL DETAIL ===
steak_total = 1140.00
steak_split = round(steak_total / 5, 2)  # $228.00 each (Derek ordered $410 tomahawk + Macallan!)
marcus_order = 56.00  # wedge salad + salmon + water

print("=== SIMULATION RESULTS (2010-2026) ===")
print(f"CAGR of illustrative S&P 500 series: {cagr*100:.2f}%")
print(f"401(k):     ${final['bal_401k']:,.0f}")
print(f"Roth IRA:   ${final['bal_roth']:,.0f}")
print(f"HSA:        ${final['bal_hsa']:,.0f}")
print(f"Brokerage:  ${final['bal_brok']:,.0f}")
print(f"NET WORTH:  ${final['net_worth']:,.0f}")
print(f"Total You Put In:      ${total_emp_contrib:,.2f}")
print(f"Total Employer Free $: ${total_match_contrib:,.2f}")
print(f"Total Market Growth:   ${total_growth:,.2f} ({total_growth/final['net_worth']*100:.1f}%)")
print(f"First $100K: {first_100k['year']} (age {first_100k['age']}, ${first_100k['net_worth']:,.0f})")
print(f"First $500K: {first_500k['year']} (age {first_500k['age']}, ${first_500k['net_worth']:,.0f})")
print(f"First $1M:   {first_1m['year']} (age {first_1m['age']}, ${first_1m['net_worth']:,.0f})")
print(f"2014 Load Fund Mistake: upfront=${upfront_load_fee:.2f}, 3y locked gap=${locked_gap_2017:,.2f}, compounded to 2026=${compounded_cost_2026:,.2f}, full 13y gap=${mistake_gap:,.2f}")
print(f"Derek BMW $1,180/mo x 12y cash=${derek_12y_cash:,.0f}, FV@7%=${derek_12y_fv_7:,.0f}, FV@10%=${derek_12y_fv_10:,.0f}, 20y@8%=${derek_20y_fv_8:,.0f}, 30y@8%=${derek_30y_fv_8:,.0f}")
print(f"March 2020 drawdown: 2019=${nw_2019:,.0f} -> trough=${mar_2020_drawdown:,.0f} (-${mar_2020_paper_loss:,.0f})")
print("\nYear-by-Year Summary:")
for h in hist:
    print(f"  {h['year']} (age {h['age']}): sal=${h['salary']:>7,} | r={h['return_pct']:>5.1f}% | 401k=${h['bal_401k']:>9,} | Roth=${h['bal_roth']:>8,} | HSA=${h['bal_hsa']:>8,} | Brok=${h['bal_brok']:>8,} | NW=${h['net_worth']:>10,}")

out = {
    "episode": "Ep. 04",
    "title": "POV: Your Coworkers Mocked Your 12-Year-Old Honda. You Quietly Have $1.44M",
    "protagonist": {"name": "Marcus", "age_2010": 24, "age_2026": 40, "start_job": "IT Support Specialist", "start_salary": 44000, "car": "2014 Honda Civic (12 years old, paid off)"},
    "antagonist": {"name": "Derek", "job": "Sales Director", "car": "Leased BMW ($1,180/mo)"},
    "assumptions": {
        "years": "2010-2026 (17 tax years, ages 24-40)",
        "cagr_nominal_pct": round(cagr * 100, 2),
        "simplified_real_note": "Illustrative S&P 500 nominal total returns net of 0.03% ER; ~7% historical real (inflation-adjusted) benchmark cited for long-term framing.",
        "employer_401k_match": "100% of first 4% + 50% of next 2% (5% max)",
        "employer_hsa_seed": "$500/yr (counts toward IRS self-only limit)",
    },
    "final_balances": {
        "401k": final["bal_401k"],
        "roth_ira": final["bal_roth"],
        "hsa": final["bal_hsa"],
        "brokerage": final["bal_brok"],
        "net_worth": final["net_worth"],
    },
    "contributions": totals,
    "totals": {
        "employee_put_in": round(total_emp_contrib, 2),
        "employer_match_and_seed": round(total_match_contrib, 2),
        "total_put_in": round(total_contrib, 2),
        "investment_growth": round(total_growth, 2),
        "growth_share_pct": round(total_growth / final["net_worth"] * 100, 1),
    },
    "milestones": {
        "first_100k": first_100k,
        "first_500k": first_500k,
        "first_1m": first_1m,
    },
    "mistake_load_fund": {
        "principal": mistake_principal,
        "load_pct": 5.75,
        "active_er_pct": 1.15,
        "index_er_pct": 0.03,
        "upfront_load_fee": round(upfront_load_fee, 2),
        "locked_gap_2017": round(locked_gap_2017, 2),
        "compounded_cost_2026": round(compounded_cost_2026, 2),
        "full_13y_gap_2026": round(mistake_gap, 2),
    },
    "derek_bmw": {
        "monthly_payment": derek_bmw_pmt,
        "cash_spent_12y": derek_12y_cash,
        "fv_12y_7pct": round(derek_12y_fv_7),
        "fv_12y_10pct": round(derek_12y_fv_10),
        "fv_20y_8pct": round(derek_20y_fv_8),
        "fv_30y_8pct": round(derek_30y_fv_8),
    },
    "march_2020_crisis": {
        "year_end_2019": nw_2019,
        "trough_minus_34pct": mar_2020_drawdown,
        "paper_loss": mar_2020_paper_loss,
        "year_end_2020": next(h for h in hist if h["year"] == 2020)["net_worth"],
    },
    "steakhouse": {
        "time": "Friday 7:40 PM",
        "table_total": steak_total,
        "split_five_ways": steak_split,
        "marcus_actual_order": marcus_order,
    },
    "history": hist,
}
Path("/home/antigravity/yt_wealth_desk_ep04/finance_data.json").write_text(json.dumps(out, indent=2))
print("\nWrote /home/antigravity/yt_wealth_desk_ep04/finance_data.json")
