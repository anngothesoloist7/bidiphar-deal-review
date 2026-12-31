"""Step 4a: prepare the two kinds of review.

1. data/extracted/agent_c/tasks.csv   figures flagged as unusual, WITHOUT the extracted value,
                                      for agent C to read again from the filing
2. outputs/verification.xlsx          the analyst's manual check
     Blind 15   one company and year to find by hand, timed, before seeing any AI figure
     Sample 20  random figures with the extracted value, to confirm against the PDF

An existing verification.xlsx is never overwritten, because it may hold manual work.
Usage:  .venv/bin/python src/06_make_check_files.py
"""
import csv
import json
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ["net_revenue", "cogs", "selling_admin_expense", "profit_before_tax", "net_profit_parent",
         "cash_and_deposits", "trade_receivables", "inventory", "total_assets", "trade_payables",
         "total_debt", "equity", "depreciation_amortization", "operating_cash_flow", "capex"]
BLIND = ("TRA", "FY2023")     # not DBD, whose figures the analyst has already seen
SEED, SAMPLE = 2026, 20
SOURCE = {"FY2023": "FY2024", "FY2024": "FY2025", "FY2025": "FY2025",
          "9M2025": "Q3_2026", "9M2026": "Q3_2026"}
INPUT = PatternFill("solid", fgColor="FFF9DB")
HEAD = PatternFill("solid", fgColor="1F3A5F")


def core_figures():
    """The 180 annual figures plus 16 nine-month figures used in the analysis."""
    rows = []
    for path in sorted((ROOT / "data/extracted/agent_a").glob("*.json")):
        for r in json.loads(path.read_text(encoding="utf-8")):
            wanted = ITEMS if r["period"].startswith("FY") else ["net_revenue", "net_profit_parent"]
            if r["item"] in wanted and r["report"] == f"{r['company']}_{SOURCE[r['period']]}":
                rows.append(r)
    return rows


def table(ws, top, header, rows, widths, inputs):
    for c, (name, width) in enumerate(zip(header, widths), 1):
        cell = ws.cell(top, c, name)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[cell.column_letter].width = width
    for i, row in enumerate(rows, top + 1):
        for c, value in enumerate(row, 1):
            cell = ws.cell(i, c, value)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if c in inputs:
                cell.fill = INPUT
            if isinstance(value, int) or c in inputs:
                cell.number_format = "#,##0"
    ws.freeze_panes = ws.cell(top + 1, 1)


def main():
    figures = core_figures()
    assert len(figures) == 196, len(figures)

    with open(ROOT / "outputs/flags.csv", newline="", encoding="utf-8") as f:
        flagged = sorted({(r["company"], r["period"], r["item"]) for r in csv.DictReader(f)
                          if r["check"] in ("jump", "unit", "arithmetic", "restated")})
    pages = {(r["company"], r["period"], r["item"]): r for r in figures}
    with open(ROOT / "data/extracted/agent_c/tasks.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["company", "period", "item", "report", "page"])
        for key in flagged:
            r = pages.get(key)
            out.writerow([*key, *([r["report"], r["page"]] if r else
                                  [f"{key[0]}_{SOURCE[key[1]]}", ""])])
    print(f"{len(flagged)} flagged figures listed for agent C")

    path = ROOT / "outputs/verification.xlsx"
    if path.exists():
        print("verification.xlsx already exists; left unchanged")
        return
    blind = [r for r in figures if (r["company"], r["period"]) == BLIND]
    rest = [r for r in figures if (r["company"], r["period"]) != BLIND]
    sample = sorted(random.Random(SEED).sample(rest, SAMPLE), key=lambda r: (r["report"], r["page"]))

    wb = Workbook()
    ws = wb.active
    ws.title = "Blind 15"
    ws["A1"] = f"Find these 15 figures yourself: {BLIND[0]}, {BLIND[1]}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = (f"Open data/raw/{BLIND[0]}_{SOURCE[BLIND[1]]}.pdf and use the prior-year column "
                "(Nam truoc / So dau nam). Fill the yellow cells, full VND. Do not look at AI figures first.")
    ws["A3"], ws["A4"] = "Start time (hh:mm)", "End time (hh:mm)"
    ws["B3"].fill = ws["B4"].fill = INPUT
    ws["B3"].number_format = ws["B4"].number_format = "hh:mm"
    ws["C3"], ws["D3"] = "Minutes", '=IF(COUNT(B3:B4)=2,(B4-B3)*1440,"")'
    codes = {"cash_and_deposits": "110 + 123", "selling_admin_expense": "25 + 26",
             "total_debt": "320 + 338"}
    table(ws, 6, ["Item", "Value you found (VND)", "PDF page", "Code in the report"],
          [[i, None, None, codes.get(i) or next(r["code"] for r in blind if r["item"] == i)]
           for i in ITEMS], [30, 28, 12, 22], {2, 3})

    ws = wb.create_sheet("Sample 20")
    ws["A1"] = "Check each figure against the PDF page"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Correct: type 1 in OK. Wrong: leave OK empty and type the right figure. Do not edit the extracted value."
    table(ws, 4, ["Report (data/raw)", "PDF page", "Period", "Item", "Label in the report",
                  "Extracted value (VND)", "OK", "Correct value (VND)", "Comment"],
          [[r["report"] + ".pdf", r["page"], r["period"], r["item"],
            " + ".join(c["label"] for c in r["components"]) or r["label"], r["value"],
            None, None, None] for r in sample],
          [20, 9, 10, 26, 48, 24, 7, 24, 30], {7, 8, 9})
    check = DataValidation(type="list", formula1='"1"', allow_blank=True)
    ws.add_data_validation(check)
    check.add(f"G5:G{4 + SAMPLE}")
    wb.save(path)
    print(f"verification.xlsx: {len(blind)} blind figures, {len(sample)} sampled figures")


if __name__ == "__main__":
    main()
