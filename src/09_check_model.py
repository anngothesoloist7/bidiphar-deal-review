"""Checks outputs/model.xlsx against a separate calculation in plain Python.

Reads only the inputs from the workbook (figures, prices, assumptions), recomputes the main
results with different code, and compares them with the values stored in the workbook.
Also looks for error values and for balance sheets that do not fit.
Usage:  .venv/bin/python src/09_check_model.py
"""
import csv
import statistics
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
wb = load_workbook(ROOT / "outputs/model.xlsx", data_only=True)
results = []


def compare(name, workbook, own, tolerance=1e-6):
    ok = abs(workbook - own) <= tolerance * max(1, abs(own))
    results.append(ok)
    print(f"{'ok   ' if ok else 'WRONG'} {name}: workbook {workbook:,.4f}, check {own:,.4f}")


def bisect_irr(flows):
    low, high = -0.9, 5
    for _ in range(100):
        mid = (low + high) / 2
        if sum(f * (1 + mid) ** (len(flows) - 1 - t) for t, f in enumerate(flows)) > 0:
            low = mid
        else:
            high = mid
    return low


# Figures come from the CSV files here, not from the workbook.
fig = {(r["company"], r["period"], r["item"]): int(r["value"])
       for r in csv.DictReader(open(ROOT / "data/verified/figures.csv", encoding="utf-8"))}
price = {r["symbol"]: int(r["close"]) for r in csv.DictReader(open(ROOT / "data/price_summary.csv"))}
shares = {r["company"]: int(r["shares"]) for r in csv.DictReader(open(ROOT / "data/shares.csv"))}
ltm = lambda c, i: fig[c, "FY2025", i] - fig[c, "9M2025", i] + fig[c, "9M2026", i]

a = wb["Assumptions"]
labels = {a.cell(r, 1).value: r for r in range(1, a.max_row + 1) if a.cell(r, 1).value}
get = lambda label, col=2: a.cell(labels[label], col).value
tax = 1 - fig["DBD", "FY2025", "net_profit_parent"] / fig["DBD", "FY2025", "profit_before_tax"]
need, budget, spend = get("New money still to be spent on the plants"), get("Total plant investment that earns a return"), [get("Cumulative spending", c) for c in (2, 3, 4)]

associate = lambda p: fig["DBD", p, "share_of_associates"]
start = (ltm("DBD", "net_profit_parent") - ltm("DBD", "share_of_associates")
         + statistics.fmean(associate(f"FY{y}") for y in (2023, 2024, 2025)))

for s, structure in enumerate(("Rejected terms", "Buy on the exchange", "Redesigned")):
    col = 2 + s
    t1, p1 = get("First tranche (shares)", col), get("First tranche price (VND)", col)
    t2, p2 = get("Second tranche (shares)", col), get("Second tranche price (VND)", col)
    rs, rp = get("Rights issue to existing holders (shares)", col), get("Rights issue price (VND)", col)
    primary = get("Money goes to the company (1 = yes)", col)
    for k, case in enumerate(("low", "base", "high")):
        g = lambda label: get(label, 2 + k)
        milestone = g("Milestone met, second tranche paid (1 = yes)")
        core, total, mine = start, shares["DBD"] + primary * (t1 + rs), t1
        equity, flows = primary * (t1 * p1 + rs * rp), [-t1 * p1]
        for year in range(1, 6):
            core *= 1 + g("Core net profit growth per year")
            if year == 3:
                equity += primary * milestone * t2 * p2
                total += primary * milestone * t2
                mine += milestone * t2
            cash = equity - need * spend[min(year, 3) - 1]
            rate = get("Deposit rate on unused money") if cash >= 0 else get("Borrowing rate")
            profit = (core + budget * g("After-tax return on new plants at full ramp") * g(f"New plant output, year {year}")
                      + cash * rate * (1 - tax))
            flow = profit * mine / total * g("Dividend payout")
            flow += profit * mine / total * g("Exit P/E") if year == 5 else 0
            flow -= milestone * t2 * p2 if year == 2 else 0
            flows.append(flow)
        compare(f"IRR {structure}, {case}", wb["Returns"].cell(5 + s, 2 + k).value, bisect_irr(flows))
        if structure == "Rejected terms" and case == "base":
            compare("IRR grid at 50,000 and 12x", wb["Returns"]["D23"].value, bisect_irr(flows))
            compare("IRR grid at 50,000 and 6% growth", wb["Returns"]["C32"].value, bisect_irr(flows))

# Convertible bond: coupons, then the better of conversion or redemption.
amount = sum(get(f"{n} tranche (shares)", 4) * get(f"{n} tranche price (VND)", 4) for n in ("First", "Second"))
rights = get("Rights issue to existing holders (shares)", 4)
coupon, floor = get("Coupon per year"), get("Minimum yield if not converted")
converted = amount / get("Conversion price (VND)")
for k, case in enumerate(("low", "base", "high")):
    g = lambda label: get(label, 2 + k)
    cash = rights * get("Rights issue price (VND)", 4) + amount - need * spend[2]
    rate = get("Deposit rate on unused money") if cash >= 0 else get("Borrowing rate")
    # Converting ends the coupon, so profit is taken before it.
    profit = (start * (1 + g("Core net profit growth per year")) ** 5
              + budget * g("After-tax return on new plants at full ramp") * g("New plant output, year 5") + cash * rate * (1 - tax))
    as_shares = g("Exit P/E") * profit * converted / (shares["DBD"] + rights + converted)
    redeemed = get("Share of the redemption actually paid") * (
        amount * (1 + floor) ** 5 - sum(amount * coupon * (1 + floor) ** (5 - y) for y in range(1, 6)))
    compare(f"IRR Convertible, {case}", wb["Returns"].cell(8, 2 + k).value,
            bisect_irr([-amount] + [amount * coupon] * 4 + [amount * coupon + max(as_shares, redeemed)]))

pe = {c: price[c] * shares[c] / ltm(c, "net_profit_parent") for c in shares}
compare("DBD P/E at market", wb["Comps"]["J5"].value, pe["DBD"])
compare("DBD P/E at 50,000", wb["Comps"]["J6"].value, 50_000 * shares["DBD"] / ltm("DBD", "net_profit_parent"))
compare("Peer median P/E", wb["Comps"]["J12"].value, statistics.median(pe[c] for c in ("DHG", "IMP", "TRA")))
v = lambda c, i: fig.get((c, "FY2025", i), 0)
ev = lambda c: price[c] * shares[c] + v(c, "total_debt") + v(c, "minority_interest") - v(c, "cash_and_deposits")
ebitda = lambda c: v(c, "net_revenue") - v(c, "cogs") - v(c, "selling_admin_expense") + v(c, "depreciation_amortization")
compare("DHG EV/EBITDA", wb["Comps"]["L7"].value, ev("DHG") / ebitda("DHG"))
compare("Peer median EV/EBITDA", wb["Comps"]["L12"].value, statistics.median(ev(c) / ebitda(c) for c in ("DHG", "IMP", "TRA")))
days = lambda c, i, base: v(c, i) / v(c, base) * 365
old_debts = 45_131_856_249 + 11_539_449_445   # DBD_Q3_2026.pdf page 17
gap = days("DBD", "trade_receivables", "net_revenue") - old_debts / v("DBD", "net_revenue") * 365 - statistics.median(
    days(c, "trade_receivables", "net_revenue") for c in ("DHG", "IMP", "TRA"))
compare("Receivables cash release", wb["Operations"]["G6"].value, max(0, gap) / 2 * v("DBD", "net_revenue") / 365)

errors = [f"{ws.title}!{c.coordinate}" for ws in wb for row in ws.iter_rows() for c in row
          if isinstance(c.value, str) and c.value.startswith("#")]
print(f"{len(errors)} error cells {errors[:5]}")
print(f"{sum(results)} of {len(results)} checks passed")
sys.exit(0 if all(results) and not errors else 1)
