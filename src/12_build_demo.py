"""Step 8b: build the interactive demo page and prove that it matches the workbook.

The page repeats the return calculation in JavaScript. This script fills it with inputs from
the model, opens it in headless Chrome, and compares its twelve results with outputs/model.xlsx.

Output: docs/index.html (one file; works from disk or on GitHub Pages)
Usage:  .venv/bin/python src/12_build_demo.py
"""
import csv
import html
import importlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
book = load_workbook(ROOT / "outputs/model.xlsx", data_only=True)
A, R, C, T, P = (book[n] for n in ("Assumptions", "Returns", "Comps", "Ratios", "Approval"))
rows = {A.cell(r, 1).value: r for r in range(1, A.max_row + 1) if A.cell(r, 1).value}


def a(label, column=2):
    value = A.cell(rows[label], column).value
    assert value is not None, label
    return value


def main():
    checks = {r["fact"]: r["value"] for r in csv.DictReader(open(ROOT / "data/verified/summary.csv"))}
    pct, x = "{:.1%}".format, "{:.1f}x".format
    line = lambda name, cells, style: [name, *[style(v) for v in cells]]
    ratio = lambda row: [T[f"{c}{row}"].value for c in "DGJM"]
    comps = lambda column: [C[f"{column}{r}"].value for r in (5, 7, 8, 9)]
    data = {
        "a": {
            "base": a("Starting net profit"), "shares": a("Existing shares"), "need": a("New money still to be spent on the plants"),
            "budget": a("Total plant investment that earns a return"), "borrow": a("Borrowing rate"),
            "deposit": a("Deposit rate on unused money"), "tax": a("Tax rate"), "min": a("Minimum IRR for a listed minority stake"),
            "spend": [a("Cumulative spending", c) for c in (2, 3, 4)], "offered": a("First tranche (shares)"),
            "stage": a("First tranche (shares)", 4), "rightsShares": a("Rights issue to existing holders (shares)", 4),
            "rightsPrice": a("Rights issue price (VND)", 4), "bond": a("Amount"), "coupon": a("Coupon per year"),
            "minYield": a("Minimum yield if not converted")},
        "prices": [*[a("First tranche price (VND)", c) for c in (2, 3, 4)], a("Conversion price (VND)")],
        "cases": [{"growth": a("Core net profit growth per year", c), "ret": a("After-tax return on new plants at full ramp", c),
                   "ramp": [a(f"New plant output, year {y}", c) for y in range(1, 6)], "payout": a("Dividend payout", c),
                   "pe": a("Exit P/E", c), "t2": a("Milestone met, second tranche paid (1 = yes)", c)} for c in (2, 3, 4)],
        "vote": [round(P[f"C{r}"].value * 100, 2) for r in (5, 6, 7)],
        "finds": [
            [pct(C["J15"].value), f"premium over the market price at VND 50,000. The shares closed at VND {C['B5'].value:,}."],
            [pct(T["D29"].value), "change in nine-month profit once a rubber associate is excluded. Reported profit rose " + pct(T["D27"].value) + "."],
            [pct(P["C11"].value), "support if the state fund, also a lender to the company, voted against and changed its mind. The charter asks for 65% for changes to share capital."]],
        "peers": [["", "Bidiphar", "DHG Pharma", "Imexpharm", "Traphaco"], line("Revenue growth", ratio(6), pct), line("EBITDA margin", ratio(10), pct),
                  line("Return on equity", ratio(12), pct), line("Receivable days", ratio(18), "{:.0f}".format),
                  line("P/E, last 12 months", comps("J"), x), line("P/E at 60-day average price", comps("M"), x), line("EV/EBITDA", comps("L"), x)],
        "steps": [["Crawl and download", "12 filings from 4 companies, plus the meeting minutes and charter."],
                  ["Extract twice", "Agents A and B each read 196 figures without seeing the other's work. All 196 agreed."],
                  ["Test and re-read", "Scripts run accounting checks. Agent C re-read 18 unusual figures blind; all matched."],
                  ["Human check", f"I compared {checks['analyst_checked']} random figures with the PDFs and found {checks['analyst_errors']} errors."],
                  ["Model and challenge", "20 results recalculated with separate code. A sceptical agent then attacked the memo and exposed modelling errors, now fixed."]],
        "date": book["Data"]["B76"].value,
    }
    page = (ROOT / "src/demo_template.html").read_text(encoding="utf-8")
    page = page.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out = ROOT / "docs/index.html"
    out.write_text(page, encoding="utf-8")

    chrome = next((c for c in importlib.import_module("10_make_memo").CHROME if c and Path(c).exists()), None)
    if not chrome:
        sys.exit("docs/index.html written, but not checked: Google Chrome was not found.")
    with tempfile.TemporaryDirectory() as tmp:
        dom = subprocess.run([chrome, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}", "--dump-dom", out.as_uri()],
                             check=True, capture_output=True, text=True, timeout=50).stdout
    found = re.search(r'data-check="([^"]+)"', dom)
    if not found or "Clears the 15% minimum" not in dom:
        sys.exit("The demo page did not run correctly.")
    page_irr = json.loads(html.unescape(found[1]))
    gaps = [abs(page_irr[case][s] - R.cell(5 + s, 2 + case).value) for case in range(3) for s in range(4)]
    print(f"demo: {sum(g < 1e-6 for g in gaps)} of 12 IRRs match the workbook")
    sys.exit(0 if max(gaps) < 1e-6 else 1)


if __name__ == "__main__":
    main()
