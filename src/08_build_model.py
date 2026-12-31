"""Steps 5 and 6: build outputs/model.xlsx from verified figures, prices and deal facts.

Sheets: Data, Assumptions, Ratios, Comps, Returns, Operations, Approval.
All results are live formulas. Blue cells are inputs and can be changed in Excel.
Change the proposed assumptions in ASSUMPTIONS below (and in the file) only with a reason.
Usage:  .venv/bin/python src/08_build_model.py
"""
import csv
from pathlib import Path

from xl import Book

ROOT = Path(__file__).resolve().parents[1]
CO = ["DBD", "DHG", "IMP", "TRA"]
ITEMS = ["net_revenue", "cogs", "selling_admin_expense", "profit_before_tax", "net_profit_parent",
         "cash_and_deposits", "trade_receivables", "inventory", "total_assets", "trade_payables",
         "total_debt", "equity", "depreciation_amortization", "operating_cash_flow", "capex",
         "minority_interest"]
PERIODS = {"FY2023": "C", "FY2024": "D", "FY2025": "E", "9M2025": "F", "9M2026": "G"}
BLUE, NAVY = "#0000FF", "#1F3A5F"
STYLES = {
    "text": {}, "wrap": {"text_wrap": True, "valign": "top"}, "bold": {"bold": True},
    "title": {"bold": True, "font_size": 14, "font_color": NAVY},
    "note": {"italic": True, "font_color": "#666666"},
    "head": {"bold": True, "font_color": "#FFFFFF", "bg_color": NAVY, "text_wrap": True, "align": "center"},
    "section": {"bold": True, "bg_color": "#DCE6F1"},
    "bn": {"num_format": "#,##0.0,,,;(#,##0.0,,,);-"}, "bnb": {"num_format": "#,##0.0,,,;(#,##0.0,,,);-", "bold": True},
    "vnd": {"num_format": "#,##0;(#,##0);-"}, "pct": {"num_format": "0.0%;(0.0%);0.0%"},
    "pctb": {"num_format": "0.0%;(0.0%);0.0%", "bold": True, "bg_color": "#EAF3E6"},
    "x": {"num_format": '0.0"x";(0.0"x")'}, "xb": {"num_format": '0.0"x";(0.0"x")', "bold": True},
    "x2": {"num_format": '0.00"x"', "bold": True}, "days": {"num_format": "0"}, "daysb": {"num_format": "0", "bold": True},
    "in_vnd": {"num_format": "#,##0", "font_color": BLUE}, "in_pct": {"num_format": "0.0%", "font_color": BLUE},
    "in_x": {"num_format": '0.0"x"', "font_color": BLUE}, "in_bn": {"num_format": "#,##0.0,,,", "font_color": BLUE},
    "in_n": {"num_format": "0", "font_color": BLUE},
}
# Proposed by AI, approved by the analyst on 31 Dec 2026: name, low, base, high, style, reason
ASSUMPTIONS = [
    ("growth", "Core net profit growth per year", .02, .06, .10, "in_pct",
     "FY2023-25 growth was 4.2% a year. Base allows some improvement; high is near management's 9% plan for 2026 profit before tax."),
    ("return", "After-tax return on new plants at full ramp", .08, .13, .17, "in_pct",
     "Company ROE was about 17% in FY2025. New regulated plants usually earn less at first, so base is below it."),
    ("ramp1", "New plant output, year 1", 0, 0, 0, "in_pct", "Under construction."),
    ("ramp2", "New plant output, year 2", 0, 0, .20, "in_pct", "Sterile plant EU-GMP is targeted by end-2028."),
    ("ramp3", "New plant output, year 3", 0, .30, .50, "in_pct", "OSD plant was planned to operate from 2029."),
    ("ramp4", "New plant output, year 4", 0, .60, .80, "in_pct", "Low case: about two years late, as past EU-GMP work has been."),
    ("ramp5", "New plant output, year 5", .30, .90, 1, "in_pct", "Low case has barely started when the investor exits."),
    ("payout", "Dividend payout", .50, .60, .60, "in_pct", "FY2025: VND 2,000 per share, about 65% of profit. Capex should hold it slightly lower."),
    ("exit_pe", "Exit P/E", 9.5, 12, 14, "in_x", "Low: today's peer median. Base: DBD today. High: below the 15x implied by VND 50,000."),
    ("tranche2", "Milestone met, second tranche paid (1 = yes)", 0, 1, 1, "in_n", "Second tranche is due only after EU-GMP certification."),
]
STRUCTURES = [("Rejected terms", "A"), ("Buy on the exchange", "B"), ("Redesigned", "C")]


def load():
    read = lambda p: list(csv.DictReader(open(ROOT / p, newline="", encoding="utf-8")))
    figures = {(r["company"], r["period"], r["item"]): r for r in read("data/verified/figures.csv")}
    return (figures, {r["symbol"]: r for r in read("data/price_summary.csv")},
            {r["company"]: r for r in read("data/shares.csv")},
            {r["fact"]: r for r in read("data/deal_facts.csv")})


def data_row(company, item):
    return 5 + CO.index(company) * 17 + ITEMS.index(item)


def D(company, item, column):
    return f"Data!${column}${data_row(company, item)}"


def market(company, column):
    return f"Data!${column}${76 + CO.index(company)}"


def data_sheet(b, figures, prices, shares):
    s = "Data"
    b.sheet(s, [11, 27, 13, 13, 13, 13, 13, 13, 44, 20])
    b.put(s, "A1", "Verified figures (VND billion; cells hold full VND)", "title")
    b.put(s, "A2", "LTM = FY2025 - 9M 2025 + 9M 2026. Sources are PDF pages of the filings listed in data/sources.csv.", "note")
    b.row(s, 4, ["Company", "Item", *PERIODS, "LTM", "Source (report, PDF page)", "Status"], "head")
    for c in CO:
        for item in ITEMS:
            r = data_row(c, item)
            b.row(s, r, [c, item], "text")
            found = [(p, figures[c, p, item]) for p in PERIODS if (c, p, item) in figures]
            for p, f in found:
                b.put(s, f"{PERIODS[p]}{r}", int(f["value"]), "in_bn")
            if not found:
                for col in "CDE":
                    b.put(s, f"{col}{r}", 0, "in_bn")
                b.put(s, f"I{r}", "No minority interest reported", "note")
                continue
            if any(p == "9M2026" for p, _ in found):
                b.put(s, f"H{r}", f"=E{r}-F{r}+G{r}", "bnb")
            pages = {}
            for _, f in found:
                pages.setdefault(f["report"], f["page"])
            b.put(s, f"I{r}", "; ".join(f"{k} p{v}" for k, v in pages.items()), "note")
            statuses = {f["status"] for _, f in found}
            b.put(s, f"J{r}", next((x for x in ("agents differ", "manually corrected", "manually confirmed")
                                    if x in statuses), "agents agree"), "note")
    b.put(s, "A73", "Market data", "section")
    b.row(s, 75, ["Company", "Price date", "Close (VND)", "60-day average", "Shares", "Daily value (VND bn)",
                  None, None, "Share count source"], "head")
    for c in CO:
        r, p, n = 76 + CO.index(c), prices[c], shares[c]
        b.row(s, r, [c, p["date"], int(p["close"]), int(p["average_60d"]), int(n["shares"]),
                     int(p["average_daily_value_60d"]), None, None, f"{n['source_file']} p{n['page']}"],
              ["text", "text", "in_vnd", "in_vnd", "in_vnd", "in_bn", "", "", "note"])


def assumptions_sheet(b, facts):
    s = "Assumptions"
    b.sheet(s, [46, 16, 16, 16, 90])
    b.put(s, "A1", "Assumptions", "title")
    b.put(s, "A2", "Blue = input. Operating cases: proposed by AI, approved by the analyst on 31 Dec 2026. Deal terms and common inputs: proposed by AI.", "note")
    b.row(s, 4, ["Operating cases", "Low", "Base", "High", "Reason"], "head")
    where = {}
    for i, (key, name, low, base, high, style, why) in enumerate(ASSUMPTIONS, 5):
        b.row(s, i, [name, low, base, high, why], ["text", style, style, style, "note"])
        where[key] = i
    r = 17
    b.row(s, r, ["Common inputs", "Value", None, None, "Source or reason"], ["head", "head", "", "", "head"])
    common = [
        ("base_profit", "Starting net profit", f"={D('DBD', 'net_profit_parent', 'H')}-Ratios!F33+Ratios!E33", "bn",
         "Last 12 months, with the rubber associate's profit set to its three-year average because the latest figure is unusually high."),
        ("existing", "Existing shares", f"={market('DBD', 'E')}", "vnd", "Data sheet"),
        ("market", "Market price", f"={market('DBD', 'C')}", "vnd", "Close on the date in the Data sheet"),
        ("need", "New money still to be spent on the plants", int(facts["expected_proceeds"]["value"]), "in_bn",
         "The amount the board planned to raise. Budget less VND 615bn already built at Nhon Hoi leaves about the same (VND 1,095bn)."),
        ("borrow", "Borrowing rate", .07, "in_pct", "Top of the 5.5-7.0% range on DBD's existing plant loan (FY2025 note 19)."),
        ("deposit", "Deposit rate on unused money", .05, "in_pct", "Assumption; below the borrowing rate."),
        ("tax", "Tax rate", f"=1-{D('DBD', 'net_profit_parent', 'E')}/{D('DBD', 'profit_before_tax', 'E')}", "pct", "FY2025 effective rate"),
        ("target", "Target IRR", .20, "in_pct", "Typical private equity target; set in the project plan."),
        ("minimum", "Minimum IRR for a listed minority stake", .15, "in_pct", "Assumption: lower than the target because the shares are listed."),
        ("lockup", "Discount for the one-year lock-up", .10, "in_pct", "Judgement. Locked shares should cost less than shares that can be sold any day."),
        ("budget", "Total plant investment that earns a return", int(facts["use_small_volume_sterile_plant"]["value"]) + int(facts["use_osd_non_betalactam_plant"]["value"]), "in_bn",
         "Budgets of both plants. Assumes the plant being built at Nhon Hoi is the sterile plant; confirm in due diligence."),
    ]
    for i, (key, name, value, style, why) in enumerate(common, r + 1):
        b.row(s, i, [name, value], ["text", style])
        b.put(s, f"E{i}", why, "note")
        where[key] = i
    r = 30
    b.row(s, r, ["Share of plant money spent by year end", "Year 1", "Year 2", "Years 3-5", "Reason"], "head")
    b.row(s, r + 1, ["Cumulative spending", .5, 1, 1, "Two-year build"], ["text", "in_pct", "in_pct", "in_pct", "note"])
    r = 34
    b.row(s, r, ["Deal structures", "Rejected terms", "Buy on exchange", "Redesigned", "Reason"], "head")
    n, floor = int(facts["shares_offered"]["value"]), int(facts["minimum_price"]["value"])
    deal = [
        ("t1_shares", "First tranche (shares)", n, n, 6_000_000, "in_vnd", "Redesigned: half the money up front."),
        ("t1_price", "First tranche price (VND)", floor, "=B20", 40_000, "in_vnd",
         "Redesigned: about 3% below market, close to the price after the rights issue; set to reach the minimum IRR."),
        ("t2_shares", "Second tranche (shares)", 0, 0, 6_000_000, "in_vnd", "Paid at the end of year 2, only if EU-GMP is certified."),
        ("t2_price", "Second tranche price (VND)", 0, 0, 40_000, "in_vnd", "Same price as the first tranche."),
        ("rights_shares", "Rights issue to existing holders (shares)", 0, 0, 9_448_926, "in_vnd",
         "One new share for every ten held. Answers the request to offer shares to existing holders."),
        ("rights_price", "Rights issue price (VND)", 0, 0, 35_000, "in_vnd", "About 15% below market so that holders take part."),
        ("primary", "Money goes to the company (1 = yes)", 1, 0, 1, "in_n", "Buying on the exchange pays other shareholders, not DBD."),
    ]
    for i, (key, name, a, m, c, style, why) in enumerate(deal, r + 1):
        b.row(s, i, [name, a, m, c, why], ["text", style, "vnd" if isinstance(m, str) else style, style, "note"])
        where[key] = i
    r = 44
    b.row(s, r, ["Convertible bond (with the same rights issue)", "Value", None, None, "Reason"], ["head", "head", "", "", "head"])
    bond = [
        ("cb_amount", "Amount", "=D35*D36+D37*D38", "bn", "Same money as the redesigned placement, paid up front."),
        ("cb_coupon", "Coupon per year", .06, "in_pct", "Below the 7% borrowing rate, because the holder also gets the right to convert."),
        ("cb_yield", "Minimum yield if not converted", .08, "in_pct", "Paid through a redemption premium in year 5. Above bank debt because the bond is unsecured."),
        ("cb_recovery", "Share of the redemption actually paid", 1.0, "in_pct", "100% assumes DBD repays in full. The bond is unsecured; see the sensitivity on the Returns sheet."),
        ("cb_price", "Conversion price (VND)", 44_000, "in_vnd", "About 7% above market and close to the 60-day average."),
    ]
    for i, (key, name, value, style, why) in enumerate(bond, r + 1):
        b.row(s, i, [name, value], ["text", style])
        b.put(s, f"E{i}", why, "note")
        where[key] = i
    return where


def ratios_sheet(b, figures, facts):
    s = "Ratios"
    b.sheet(s, [32] + [11] * 12)
    b.put(s, "A1", "Financial comparison", "title")
    b.put(s, "A2", "EBITDA = gross profit - selling and admin expense + depreciation; excludes financial income and associates. Days use year-end balances.", "note")
    names = ["Revenue growth", "Net profit growth", "Gross margin", "EBITDA (VND bn)", "EBITDA margin", "Net margin",
             "ROE (average equity)", "Net debt (cash) (VND bn)", "Net debt / EBITDA", "Operating cash flow / net profit",
             "Free cash flow (VND bn)", "Inventory days", "Receivable days", "Payable days", "Cash cycle (days)"]
    styles = ["pct", "pct", "pct", "bn", "pct", "pct", "pct", "bn", "x", "x", "bn", "days", "days", "days", "daysb"]
    for i, name in enumerate(names, 6):
        b.put(s, f"A{i}", name, "text")
    b.put(s, "A5", "Metric", "head")
    for ci, c in enumerate(CO):
        for yi, (year, src) in enumerate(zip(("FY2023", "FY2024", "FY2025"), "CDE")):
            col = "BCDEFGHIJKLM"[ci * 3 + yi]
            b.put(s, f"{col}4", c, "head")
            b.put(s, f"{col}5", year, "head")
            g = lambda item, k=src: D(c, item, k)
            prior = {"D": "C", "E": "D"}.get(src)
            f = [f"={g('net_revenue')}/{g('net_revenue', prior)}-1" if prior else None,
                 f"={g('net_profit_parent')}/{g('net_profit_parent', prior)}-1" if prior else None,
                 f"=1-{g('cogs')}/{g('net_revenue')}",
                 f"={g('net_revenue')}-{g('cogs')}-{g('selling_admin_expense')}+{g('depreciation_amortization')}",
                 f"={col}9/{g('net_revenue')}", f"={g('net_profit_parent')}/{g('net_revenue')}",
                 f"={g('net_profit_parent')}/AVERAGE({g('equity')}-{g('minority_interest')},{g('equity', prior)}-{g('minority_interest', prior)})" if prior else None,
                 f"={g('total_debt')}-{g('cash_and_deposits')}", f"={col}13/{col}9",
                 f"={g('operating_cash_flow')}/{g('net_profit_parent')}", f"={g('operating_cash_flow')}-{g('capex')}",
                 f"={g('inventory')}/{g('cogs')}*365", f"={g('trade_receivables')}/{g('net_revenue')}*365",
                 f"={g('trade_payables')}/{g('cogs')}*365", f"={col}17+{col}18-{col}19"]
            for i, (formula, style) in enumerate(zip(f, styles), 6):
                b.put(s, f"{col}{i}", formula or "n/a", style if formula else "note")
    b.put(s, "A23", "IMP FY2025: about VND 272bn of land cost passed through operating cash flow, not capex (FY2025 notes 13 and 14b), so both look lower than they are.", "note")
    b.put(s, "A24", "DHG cost of goods sold and expenses are as reported; no adjustments were made to any company.", "note")
    b.extra.append((s, "freeze_panes", (5, 1)))
    b.row(s, 26, ["DBD, nine months to September", "2025", "2026", "Change"], "head")
    profit = [f"={D('DBD', 'net_profit_parent', c)}" for c in "FG"]
    b.row(s, 27, ["Net profit", *profit, "=C27/B27-1"], ["text", "bn", "bn", "pct"])
    b.row(s, 28, ["Share of associates' profit", *[int(figures["DBD", p, "share_of_associates"]["value"]) for p in ("9M2025", "9M2026")]],
          ["text", "in_bn", "in_bn"])
    b.row(s, 29, ["Net profit excluding associates", "=B27-B28", "=C27-C28", "=C29/B29-1"], ["bold", "bnb", "bnb", "pct"])
    b.row(s, 32, ["DBD share of associates' profit", "FY2023", "FY2024", "FY2025", "Average", "Last 12 months"], "head")
    b.row(s, 33, ["Rubber associate", *[int(figures["DBD", y, "share_of_associates"]["value"]) for y in ("FY2023", "FY2024", "FY2025")],
                  "=AVERAGE(B33:D33)", "=D33-B28+C28"], ["text", "in_bn", "in_bn", "in_bn", "bnb", "bn"])
    b.row(s, 30, ["Operating cash flow", int(facts["cash_flow_9m_2025"]["value"]), int(facts["cash_flow_9m_2026"]["value"])], ["text", "in_bn", "in_bn"])


def comps_sheet(b, facts):
    s = "Comps"
    b.sheet(s, [34, 11, 15, 12, 11, 11, 11, 12, 11, 9, 12, 11, 12])
    b.put(s, "A1", "Trading multiples", "title")
    b.put(s, "A2", "P/E uses LTM profit to Sep 2026. EV/EBITDA uses FY2025 EBITDA and year-end 2025 balances (last audited). VND billion unless stated.", "note")
    b.row(s, 4, ["Company", "Price (VND)", "Shares", "Market value", "Debt", "Minority interest", "Cash and deposits", "Enterprise value",
                 "LTM profit", "P/E", "FY2025 EBITDA", "EV / EBITDA", "P/E at 60-day average"], "head")
    rows = [("DBD at market", "DBD", f"={market('DBD', 'C')}"), ("DBD at rejected price", "DBD", int(facts["minimum_price"]["value"])),
            ("DHG", "DHG", f"={market('DHG', 'C')}"), ("IMP at market", "IMP", f"={market('IMP', 'C')}"),
            ("TRA", "TRA", f"={market('TRA', 'C')}"), ("IMP at Livzon offer (control)", "IMP", int(facts["imp_offer_price"]["value"]))]
    ebitda = {"DBD": "D", "DHG": "G", "IMP": "J", "TRA": "M"}
    for r, (name, c, price) in enumerate(rows, 5):
        b.row(s, r, [name, price, f"={market(c, 'E')}", f"=B{r}*C{r}", f"={D(c, 'total_debt', 'E')}", f"={D(c, 'minority_interest', 'E')}",
                     f"={D(c, 'cash_and_deposits', 'E')}", f"=D{r}+E{r}+F{r}-G{r}", f"={D(c, 'net_profit_parent', 'H')}", f"=D{r}/I{r}",
                     f"=Ratios!{ebitda[c]}9", f"=H{r}/K{r}", f"={market(c, 'D')}*C{r}/I{r}" if isinstance(price, str) else None],
              ["text", "vnd" if isinstance(price, str) else "in_vnd", "vnd", "bn", "bn", "bn", "bn", "bn", "bn", "xb", "bn", "xb", "x"])
    b.put(s, "A12", "Peer median (DHG, IMP at market, TRA)", "bold")
    for col in "JLM":
        b.put(s, f"{col}12", f"=MEDIAN({col}7:{col}9)", "xb")
    b.put(s, "A13", "DBD at market, premium to median", "text")
    b.put(s, "A14", "DBD at rejected price, premium to median", "text")
    b.put(s, "M13", "=M5/M12-1", "pct")
    for col in "JL":
        b.put(s, f"{col}13", f"={col}5/{col}12-1", "pct")
        b.put(s, f"{col}14", f"={col}6/{col}12-1", "pct")
    b.put(s, "A15", "Rejected price, premium to market", "text")
    b.put(s, "J15", "=B6/B5-1", "pct")
    b.put(s, "A16", "IMP: fall from Livzon offer to market", "text")
    b.put(s, "J16", "=B8/B10-1", "pct")
    b.put(s, "A18", "Livzon paid VND 57,400 for control (67.87%). A minority investor in DBD gets no control, so that multiple is not a benchmark.", "note")
    b.put(s, "A19", "IMP fell sharply in December 2026, so its market multiple may be distorted; the 60-day column is less affected.", "note")


def returns_sheet(b, w):
    s = "Returns"
    A = lambda key, col="$B": f"Assumptions!{col}${w[key]}"
    b.sheet(s, [44] + [14] * 8)
    b.put(s, "A1", "Investor returns over five years", "title")
    b.put(s, "A2", "Every structure funds the same plants. Money not raised as equity is borrowed at the borrowing rate.", "note")
    blocks = {}
    top = 60
    for si, (sname, _) in enumerate(STRUCTURES):
        for ci, case in enumerate(("Low", "Base", "High")):
            r, sc, cc = top + (si * 3 + ci) * 18, "$" + "BCD"[si], "$" + "BCD"[ci]
            blocks[si, ci] = r
            b.row(s, r, [f"{sname}: {case} case", *[f"Year {t}" for t in range(6)]], "head")
            labels = ["Core net profit", "Profit from new plants", "New equity raised (cumulative)", "Plant money spent (cumulative)",
                      "Unused cash / (borrowing)", "Interest after tax", "Net profit", "Total shares", "Investor shares",
                      "Investment", "Dividends received", "Exit value", "Investor cash flow"]
            for k, label in enumerate(labels, r + 1):
                b.put(s, f"A{k}", label, "bold" if k in (r + 7, r + 13) else "text")
            t2 = f"{A('t2_shares', sc)}*{A('tranche2', cc)}"
            for t, col in enumerate("BCDEFG"):
                prev = "ABCDEF"[t]
                if t == 0:
                    b.put(s, f"{col}{r + 1}", f"={A('base_profit')}", "bn")
                    b.put(s, f"{col}{r + 3}", f"={A('primary', sc)}*({A('t1_shares', sc)}*{A('t1_price', sc)}+{A('rights_shares', sc)}*{A('rights_price', sc)})", "bn")
                    b.put(s, f"{col}{r + 8}", f"={A('existing')}+{A('primary', sc)}*({A('t1_shares', sc)}+{A('rights_shares', sc)})", "vnd")
                    b.put(s, f"{col}{r + 9}", f"={A('t1_shares', sc)}", "vnd")
                    b.put(s, f"{col}{r + 10}", f"=-{A('t1_shares', sc)}*{A('t1_price', sc)}", "bn")
                    b.put(s, f"{col}{r + 13}", f"={col}{r + 10}", "bnb")
                    continue
                spent = {1: "$B", 2: "$C"}.get(t, "$D")
                b.put(s, f"{col}{r + 1}", f"={prev}{r + 1}*(1+{A('growth', cc)})", "bn")
                b.put(s, f"{col}{r + 2}", f"={A('budget')}*{A('return', cc)}*{A(f'ramp{t}', cc)}", "bn")
                # The second tranche arrives at the end of year 2: it earns and votes from year 3.
                b.put(s, f"{col}{r + 3}", f"={prev}{r + 3}" + (f"+{A('primary', sc)}*{t2}*{A('t2_price', sc)}" if t == 3 else ""), "bn")
                b.put(s, f"{col}{r + 4}", f"={A('need')}*Assumptions!{spent}$31", "bn")
                b.put(s, f"{col}{r + 5}", f"={col}{r + 3}-{col}{r + 4}", "bn")
                b.put(s, f"{col}{r + 6}", f"=IF({col}{r + 5}>=0,{col}{r + 5}*{A('deposit')},{col}{r + 5}*{A('borrow')})*(1-{A('tax')})", "bn")
                b.put(s, f"{col}{r + 7}", f"={col}{r + 1}+{col}{r + 2}+{col}{r + 6}", "bnb")
                b.put(s, f"{col}{r + 8}", f"={prev}{r + 8}" + (f"+{A('primary', sc)}*{t2}" if t == 3 else ""), "vnd")
                b.put(s, f"{col}{r + 9}", f"={prev}{r + 9}" + (f"+{t2}" if t == 3 else ""), "vnd")
                b.put(s, f"{col}{r + 10}", f"=-{t2}*{A('t2_price', sc)}" if t == 2 else 0, "bn")
                b.put(s, f"{col}{r + 11}", f"={A('payout', cc)}*{col}{r + 7}*{col}{r + 9}/{col}{r + 8}", "bn")
                b.put(s, f"{col}{r + 12}", f"={A('exit_pe', cc)}*{col}{r + 7}*{col}{r + 9}/{col}{r + 8}" if t == 5 else 0, "bn")
                b.put(s, f"{col}{r + 13}", f"=SUM({col}{r + 10}:{col}{r + 12})", "bnb")
            b.row(s, r + 14, ["IRR", f"=IRR(B{r + 13}:G{r + 13})"], ["bold", "pctb"])
            b.row(s, r + 15, ["Money multiple", f"=SUM(B{r + 11}:G{r + 12})/-SUM(B{r + 10}:G{r + 10})"], ["bold", "x2"])
            # Exact price for a required IRR: money paid is spread over the tranches at one price,
            # so scale the average price by the present value of receipts over payments.
            for k, key in ((16, "minimum"), (17, "target")):
                pay = f"(-B{r + 10}+NPV({A(key)},C{r + 10}:G{r + 10})*-1)"
                b.row(s, r + k, [f"Approximate price for the {key} IRR, other cash flows unchanged (VND)",
                                 f"={A('t1_price', sc)}*NPV({A(key)},C{r + 11}:G{r + 11},0)/{pay}+{A('t1_price', sc)}*G{r + 12}/(1+{A(key)})^5/{pay}"], ["text", "vnd"])

    b.row(s, 4, ["Summary", "Low", "Base", "High", "Stake (base)", "Money in (VND bn)", "Price for minimum IRR", "Price for target IRR"], "head")
    for si, (sname, _) in enumerate(STRUCTURES):
        r, base = 5 + si, blocks[si, 1]
        b.row(s, r, [f"IRR: {sname}", *[f"=B{blocks[si, c] + 14}" for c in range(3)], f"=G{base + 9}/G{base + 8}",
                     f"=-SUM(B{base + 10}:G{base + 10})", f"=B{base + 16}", f"=B{base + 17}"],
              ["bold", "pctb", "pctb", "pctb", "pct", "bn", "vnd", "vnd"])
        b.row(s, r + 4, [f"Money multiple: {sname}", *[f"=B{blocks[si, c] + 15}" for c in range(3)]], ["text", "x2", "x2", "x2"])
    b.row(s, 13, ["Rejected price adjusted for the lock-up (VND)", f"={A('t1_price', '$B')}/(1-{A('lockup')})"], ["text", "vnd"])
    b.row(s, 14, ["  premium to market after the lock-up", f"=B13/{A('market')}-1"], ["text", "pct"])

    convertible(b, w, A)

    prices, pes, growths = [35_000, 38_000, 41_200, 45_000, 50_000], [9.5, 11, 12, 13, 14], [.02, .06, .10, .14, .18]
    flow = lambda t, p, g, pe: (
        f"({A('payout', '$C')}" + (f"+{pe}" if t == 5 else "") + f")*({A('base_profit')}*(1+{g})^{t}+{A('budget')}*{A('return', '$C')}*{A(f'ramp{t}', '$C')}"
        f"+IF({A('t1_shares')}*{p}>={A('need')}*Assumptions!{ {1: '$B', 2: '$C'}.get(t, '$D') }$31,{A('deposit')},{A('borrow')})"
        f"*({A('t1_shares')}*{p}-{A('need')}*Assumptions!{ {1: '$B', 2: '$C'}.get(t, '$D') }$31)*(1-{A('tax')}))/({A('existing')}+{A('t1_shares')})")
    for ti, (title, across, style) in enumerate([("IRR by entry price and exit P/E (base case, 23.3m new shares)", pes, "in_x"),
                                                 ("IRR by entry price and core profit growth (base case, 23.3m new shares)", growths, "in_pct")]):
        r, h = 17 + ti * 9, 225 + ti * 28
        b.put(s, f"A{r}", title, "section")
        b.put(s, f"A{r + 1}", "Entry price (VND)", "head")
        b.put(s, f"A{h - 1}", f"Working for: {title}. Cash flow per share, years 0 to 5", "section")
        for j, v in enumerate(across):
            b.put(s, f"{'BCDEF'[j]}{r + 1}", v, style)
        for i, p in enumerate(prices):
            b.put(s, f"A{r + 2 + i}", p, "in_vnd")
            for j in range(5):
                k = h + i * 5 + j
                price, top_cell = f"$A${r + 2 + i}", f"{'BCDEF'[j]}${r + 1}"
                b.put(s, f"A{k}", f"=-{price}", "vnd")
                for t, col in enumerate("BCDEF", 1):
                    g = A("growth", "$C") if ti == 0 else top_cell
                    pe = top_cell if ti == 0 else A("exit_pe", "$C")
                    b.put(s, f"{col}{k}", "=" + flow(t, price, g, pe), "vnd")
                b.put(s, f"{'BCDEF'[j]}{r + 2 + i}", f"=IRR(A{k}:F{k})", "pct")
    b.put(s, "A35", "Year-by-year working starts at row 60.", "note")
    b.put(s, "A36", "Not modelled: profit kept in the company beyond dividends (understates returns), different debt levels at exit (flatters structures with more borrowing), taxes on gains, fees, exchange rates.", "note")
    return blocks


def convertible(b, w, A):
    """Bond plus rights issue. The holder takes the better of shares or redemption in year 5."""
    s, labels = "Returns", [
        "Core net profit", "Profit from new plants", "Rights issue and bond money", "Plant money spent (cumulative)",
        "Unused cash / (bank borrowing)", "Interest after tax, including coupon", "Net profit", "Shares before conversion",
        "Bond bought", "Coupon received", "Value if converted", "Value if redeemed", "Investor cash flow"]
    for ci, case in enumerate(("Low", "Base", "High")):
        r, cc = 285 + ci * 17, "$" + "BCD"[ci]
        b.row(s, r, [f"Convertible bond: {case} case", *[f"Year {t}" for t in range(6)]], "head")
        for k, label in enumerate(labels, r + 1):
            b.put(s, f"A{k}", label, "bold" if k in (r + 7, r + 13) else "text")
        coupon = f"{A('cb_amount')}*{A('cb_coupon')}"
        for t, col in enumerate("BCDEFG"):
            prev = "ABCDEF"[t]
            b.put(s, f"{col}{r + 3}", f"={A('rights_shares', '$D')}*{A('rights_price', '$D')}+{A('cb_amount')}", "bn")
            b.put(s, f"{col}{r + 8}", f"={A('existing')}+{A('rights_shares', '$D')}", "vnd")
            if t == 0:
                b.put(s, f"{col}{r + 1}", f"={A('base_profit')}", "bn")
                b.put(s, f"{col}{r + 9}", f"=-{A('cb_amount')}", "bn")
                b.put(s, f"{col}{r + 13}", f"={col}{r + 9}", "bnb")
                continue
            spent = {1: "$B", 2: "$C"}.get(t, "$D")
            b.put(s, f"{col}{r + 1}", f"={prev}{r + 1}*(1+{A('growth', cc)})", "bn")
            b.put(s, f"{col}{r + 2}", f"={A('budget')}*{A('return', cc)}*{A(f'ramp{t}', cc)}", "bn")
            b.put(s, f"{col}{r + 4}", f"={A('need')}*Assumptions!{spent}$31", "bn")
            b.put(s, f"{col}{r + 5}", f"={col}{r + 3}-{col}{r + 4}", "bn")
            b.put(s, f"{col}{r + 6}", f"=(IF({col}{r + 5}>=0,{col}{r + 5}*{A('deposit')},{col}{r + 5}*{A('borrow')})-{coupon})*(1-{A('tax')})", "bn")
            b.put(s, f"{col}{r + 7}", f"={col}{r + 1}+{col}{r + 2}+{col}{r + 6}", "bnb")
            b.put(s, f"{col}{r + 10}", f"={coupon}", "bn")
            if t == 5:
                new = f"{A('cb_amount')}/{A('cb_price')}"
                b.put(s, f"{col}{r + 11}", f"={A('exit_pe', cc)}*({col}{r + 7}+{coupon}*(1-{A('tax')}))*({new})/({col}{r + 8}+{new})", "bn")
                b.put(s, f"{col}{r + 12}", f"={A('cb_amount')}*(1+({A('cb_yield')}-{A('cb_coupon')})*((1+{A('cb_yield')})^5-1)/{A('cb_yield')})*{A('cb_recovery')}", "bn")
                b.put(s, f"{col}{r + 13}", f"={col}{r + 10}+MAX({col}{r + 11},{col}{r + 12})", "bnb")
            else:
                b.put(s, f"{col}{r + 13}", f"={col}{r + 10}", "bnb")
        b.row(s, r + 14, ["IRR", f"=IRR(B{r + 13}:G{r + 13})"], ["bold", "pctb"])
        b.row(s, r + 15, ["Money multiple", f"=SUM(C{r + 13}:G{r + 13})/-B{r + 13}"], ["bold", "x2"])
        b.put(s, f"D{r + 14}", f'=IF(G{r + 11}>G{r + 12},"Converts","Redeemed")', "bold")
    new = f"{A('cb_amount')}/{A('cb_price')}"
    b.row(s, 8, ["IRR: Convertible bond", "=B299", "=B316", "=B333", f"={new}/(G310+{new})", f"={A('cb_amount')}"],
          ["bold", "pctb", "pctb", "pctb", "pct", "bn"])
    b.row(s, 12, ["Money multiple: Convertible bond", "=B300", "=B317", "=B334"], ["text", "x2", "x2", "x2"])


def operations_sheet(b, facts):
    s = "Operations"
    fact = lambda k: int(facts[k]["value"])
    b.sheet(s, [52, 14, 14, 14, 14, 14, 18])
    b.put(s, "A1", "Working capital opportunity at DBD, FY2025", "title")
    b.put(s, "A2", "Cash released if DBD closes half of the gap to the peer median. No release is shown where DBD is already better.", "note")
    b.row(s, 4, ["Days", *CO, "Peer median", "Half-gap cash (VND bn)"], "head")
    for r, (name, src, base) in enumerate([("Inventory days", 17, "cogs"), ("Receivable days, without two old unpaid debts at DBD", 18, "net_revenue"),
                                           ("Payable days", 19, "cogs")], 5):
        better = f"F{r}-B{r}" if src == 19 else f"B{r}-F{r}"
        own = f"=({D('DBD', 'trade_receivables', 'E')}-B14-B15)/{D('DBD', 'net_revenue', 'E')}*365" if src == 18 else f"=Ratios!D{src}"
        b.row(s, r, [name, own, *[f"=Ratios!{c}{src}" for c in "GJM"], f"=MEDIAN(C{r}:E{r})",
                     f"=MAX(0,{better})/2*{D('DBD', base, 'E')}/365"], ["text", *["days"] * 4, "daysb", "bnb"])
    b.row(s, 8, ["Total", None, None, None, None, None, "=SUM(G5:G7)"], ["bold", "", "", "", "", "", "bnb"])
    b.row(s, 9, ["Share of the plant money still to be spent", None, None, None, None, None, "=G8/Assumptions!B21"], ["text", "", "", "", "", "", "pct"])
    b.row(s, 11, ["DBD inventory days at 30 September 2026", "=B12/B13*273"], ["bold", "daysb"])
    b.row(s, 12, ["Inventory, 30 September 2026", fact("inventory_sep_2026")], ["text", "in_bn"])
    b.row(s, 13, ["Cost of goods sold, nine months", fact("cogs_9m_2026")], ["text", "in_bn"])
    b.row(s, 14, ["Old debt: Dong Nam (fully provided for)", fact("bad_debt_dong_nam")], ["text", "in_bn"])
    b.row(s, 15, ["Old debt: Kien Tao (fully provided for)", fact("bad_debt_kien_tao")], ["text", "in_bn"])
    b.put(s, "A17", "Hospitals bring about 65% of DBD's sales and often pay slowly, so part of the gap may be structural. Peers are as reported.", "note")
    b.put(s, "A18", "Year-end 2025 inventory was unusually low, so the September 2026 figure is the better starting point.", "note")


def approval_sheet(b, w, facts):
    s = "Approval"
    fact = lambda k: int(facts[k]["value"])
    b.sheet(s, [58, 18, 14, 14, 60])
    b.put(s, "A1", "Can a new deal win the shareholder vote?", "title")
    b.put(s, "A2", "Votes by holder are not published. The switch cases ASSUME the state fund and KWE voted against; both views were recorded in the minutes.", "note")
    b.row(s, 4, ["25 April 2026 vote on the placement", "Shares", "Share of votes"], "head")
    for r, (n, k) in enumerate([("For", "votes_for"), ("Against", "votes_against"), ("No opinion", "votes_no_opinion")], 5):
        b.row(s, r, [n, fact(k), f"=B{r}/B$8"], ["text", "in_vnd", "pct"])
    b.row(s, 8, ["Total", "=SUM(B5:B7)", "=SUM(C5:C7)"], ["bold", "vnd", "pct"])
    b.row(s, 10, ["If holders switch to For", "Votes for", "Share", "Above 65%?"], "head")
    b.row(s, 11, ["State fund (Dec 2025 holding)", f"=B5+B17", "=B11/B$8", '=IF(C11>=0.65,"Yes","No")'], ["text", "vnd", "pct", "text"])
    b.row(s, 12, ["KWE (Dec 2025 holding)", f"=B5+B18", "=B12/B$8", '=IF(C12>=0.65,"Yes","No")'], ["text", "vnd", "pct", "text"])
    b.row(s, 13, ["Both", f"=B5+B17+B18", "=B13/B$8", '=IF(C13>=0.65,"Yes","No")'], ["text", "vnd", "pct", "text"])
    b.put(s, "A14", "65% is the charter level for share class and number of shares; other matters need above 50%. Counsel must confirm which applies.", "note")
    b.row(s, 16, ["Known large holders", "Shares", "Stake now"], "head")
    b.row(s, 17, ["State fund (Binh Dinh, now Gia Lai)", fact("holder_state_fund"), f"=B17/Assumptions!B{w['existing']}"], ["text", "in_vnd", "pct"])
    b.row(s, 18, ["KWE Beteiligungen AG, 31 Dec 2025", 10_053_550, f"=B18/Assumptions!B{w['existing']}"], ["text", "in_vnd", "pct"])
    b.row(s, 20, ["State fund stake after the deal", "Stake", "Change"], "head")
    A = lambda key, col: f"Assumptions!{col}{w[key]}"
    new = lambda c: f"({A('existing', 'B')}+{A('t1_shares', c)}+{A('t2_shares', c)}+{A('rights_shares', c)})"
    for r, (n, f) in enumerate([("Rejected terms", f"=B17/{new('B')}"), ("Redesigned, fund does not take its rights", f"=B17/{new('D')}"),
                                ("Redesigned, fund takes its rights", f"=B17*(1+{A('rights_shares', 'D')}/{A('existing', 'B')})/{new('D')}")], 21):
        b.row(s, r, [n, f, f"=B{r}-C$17"], ["text", "pct", "pct"])
    cb = f"{A('cb_amount', 'B')}/{A('cb_price', 'B')}"
    b.row(s, 24, ["Convertible fully converted, fund takes its rights", f"=B17*(1+{A('rights_shares', 'D')}/{A('existing', 'B')})/({A('existing', 'B')}+{A('rights_shares', 'D')}+{cb})", "=B24-C$17"], ["text", "pct", "pct"])
    b.put(s, "E24", "Until conversion the fund keeps its current stake if it takes its rights.", "note")
    b.row(s, 25, ["Cost for the fund to take its rights (VND bn)", f"=B17/{A('existing', 'B')}*{A('rights_shares', 'D')}*{A('rights_price', 'D')}"], ["text", "bn"])
    b.row(s, 26, ["Fund's existing plant loan to DBD (VND bn)", fact("state_fund_loan")], ["text", "in_bn"])
    b.put(s, "E26", "The largest disclosed holder is also the plant lender.", "note")
    b.row(s, 28, ["Why not buy the stake on the exchange?", "Value"], "head")
    b.row(s, 29, ["Trading days of total market volume to buy 23.3m shares", f"={A('t1_shares', 'B')}*{A('market', 'B')}/{market('DBD', 'F')}"], ["text", "days"])
    b.put(s, "E29", "60-day average daily value. A buyer can only be part of the volume, so the real time is much longer.", "note")


def sensitivities(b, w):
    """Change one input at a time, recalculate the whole model, and store the answers as values."""
    s = "Returns"

    def trial(changes, target):
        saved = {k: b.cells["Assumptions", k] for k in changes}
        for k, v in changes.items():
            b.cells["Assumptions", k] = (v, saved[k][1])
        b.cache.clear()
        result = b.value(s, target)
        b.cells.update({("Assumptions", k): v for k, v in saved.items()})
        b.cache.clear()
        return result

    def solve(cell, goal, low, high, target):
        rising = trial({cell: high}, target) > trial({cell: low}, target)
        for _ in range(50):
            mid = (low + high) / 2
            low, high = (mid, high) if (trial({cell: mid}, target) < goal) == rising else (low, mid)
        return mid

    minimum = b.value("Assumptions", f"B{w['minimum']}")
    b.row(s, 38, ["What the convertible needs for the minimum IRR (base case, one change at a time)", "Needed", "Assumed"], "head")
    for r, (name, key, col, low, high, style) in enumerate([
            ("Core profit growth per year", "growth", "C", 0, .4, "pct"), ("After-tax return on new plants", "return", "C", 0, .8, "pct"),
            ("Exit P/E", "exit_pe", "C", 5, 40, "x"), ("Conversion price (VND)", "cb_price", "B", 15_000, 60_000, "vnd")], 39):
        b.row(s, r, [name, solve(f"{col}{w[key]}", minimum, low, high, "C8"), f"=Assumptions!{col}{w[key]}"], ["text", style, style])
    b.row(s, 43, ["Redesigned shares: tranche price for the minimum IRR (VND)", None, f"=Assumptions!D{w['t1_price']}"], ["text", "", "vnd"])
    low, high = 15_000, 60_000
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if trial({f"D{w['t1_price']}": mid, f"D{w['t2_price']}": mid}, "C7") > minimum else (low, mid)
    b.put(s, "B43", mid, "vnd")

    rights = b.value("Assumptions", f"D{w['rights_shares']}") * b.value("Assumptions", f"D{w['rights_price']}")
    cheap = {f"D{w['rights_price']}": 12_000, f"D{w['rights_shares']}": round(rights / 12_000)}
    low_growth = {f"C{w['growth']}": .042}
    b.row(s, 46, ["Other tests", "Redesigned, base", "Convertible, base", "Convertible, low"], "head")
    for r, (name, change) in enumerate([
            ("As modelled", {}), ("Rights issue priced at VND 12,000, same money raised", cheap),
            ("Core growth at the FY2023-25 rate of 4.2%", low_growth),
            ("New plants earn on VND 1,165bn only", {f"B{w['budget']}": b.value("Assumptions", f"B{w['need']}")}),
            ("DBD pays 80% of the redemption", {f"B{w['cb_recovery']}": .8}), ("DBD pays 50% of the redemption", {f"B{w['cb_recovery']}": .5}),
            ("Convertible converting at VND 40,000", {f"B{w['cb_price']}": 40_000}),
            ("Rights issue priced at VND 30,000, same money raised", {f"D{w['rights_price']}": 30_000, f"D{w['rights_shares']}": round(rights / 30_000)})], 47):
        b.row(s, r, [name, *[trial(change, c) for c in ("C7", "C8", "B8")]], ["text", "pct", "pct", "pct"])
    b.put(s, "A56", "Rows 39 to 54 are values solved by src/08_build_model.py. They do not update when inputs are changed in Excel; run the script again.", "note")


def main():
    figures, prices, shares, facts = load()
    b = Book()
    data_sheet(b, figures, prices, shares)
    where = assumptions_sheet(b, facts)
    ratios_sheet(b, figures, facts)
    comps_sheet(b, facts)
    returns_sheet(b, where)
    operations_sheet(b, facts)
    approval_sheet(b, where, facts)
    sensitivities(b, where)
    b.save(ROOT / "outputs/model.xlsx", STYLES)
    v = b.value
    print("IRR low/base/high | stake | price for minimum | price for target")
    for r in (5, 6, 7, 8):
        print(f"  {v('Returns', f'A{r}'):28}", *[f"{v('Returns', f'{c}{r}'):7.1%}" for c in "BCDE"], *[f"{v('Returns', f'{c}{r}'):9,.0f}" for c in "GH" if r < 8])
    formulas = sum(isinstance(c, str) and c.startswith("=") for c, _ in b.cells.values())
    print(f"{formulas} formulas calculated without error")


if __name__ == "__main__":
    main()
