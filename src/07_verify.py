"""Step 4b: combine agent and manual checks into verified data and an accuracy report.

Reads   outputs/verification.xlsx (filled in by the analyst), agent A, B and C results.
Writes  data/verified/figures.csv   the 196 core figures and minority interests, with corrections
        outputs/accuracy_report.md  agreement and accuracy, reported separately

A figure is "manually checked" only if the analyst typed a value or a 1 for it. Until then the
report says the manual check is pending. Agent files are never changed.
Usage:  .venv/bin/python src/07_verify.py
"""
import csv
import importlib
import json
from datetime import datetime, time
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
files = importlib.import_module("06_make_check_files")


def read(agent):
    return {(r["company"], r["period"], r["item"], r["report"]): r
            for p in sorted((ROOT / f"data/extracted/agent_{agent}").glob("*.json"))
            if p.name != "review.json" for r in json.loads(p.read_text(encoding="utf-8"))}


def minutes(start, end):
    as_minutes = lambda t: t.hour * 60 + t.minute if isinstance(t, (time, datetime)) else None
    a, b = as_minutes(start), as_minutes(end)
    return None if a is None or b is None or b <= a else b - a


def manual_checks():
    """{(company, period, item): (value or None if confirmed, comment, sheet)}"""
    wb = load_workbook(ROOT / "outputs/verification.xlsx", data_only=True)
    found, spent = {}, None
    if "Blind 15" in wb.sheetnames:      # optional; the analyst chose to skip it
        ws, (company, period) = wb["Blind 15"], files.BLIND
        for item, value, *_ in ws.iter_rows(min_row=7, values_only=True):
            if item and value is not None:
                found[company, period, item] = (int(value), "", "blind")
        spent = minutes(ws["B3"].value, ws["B4"].value)
    for report, _, period, item, _, _, ok, right, comment in \
            wb["Sample 20"].iter_rows(min_row=5, values_only=True):
        if report and (right is not None or ok in (1, "1")):
            found[report[:3], period, item] = (None if right is None else int(right), comment or "", "sample")
    return found, spent, files.SAMPLE + (len(files.ITEMS) if "Blind 15" in wb.sheetnames else 0)


def main():
    a, b = read("a"), read("b")
    both = a.keys() & b.keys()
    agree = sum(a[k]["value"] == b[k]["value"] for k in both)
    core = files.core_figures()
    key4 = lambda r: (r["company"], r["period"], r["item"], r["report"])
    core_agree = sum(b[key4(r)]["value"] == r["value"] for r in core)
    extra = [r for r in a.values()
             if (r["item"] == "minority_interest" or (r["company"], r["item"]) == ("DBD", "share_of_associates"))
             and r["report"] == f"{r['company']}_{files.SOURCE[r['period']]}"]
    manual, spent, planned = manual_checks()

    review_path = ROOT / "data/extracted/agent_c/review.json"
    review = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else []
    by_key = {(r["company"], r["period"], r["item"]): r for r in a.values()
              if r["report"] == f"{r['company']}_{files.SOURCE[r['period']]}"}
    c_match = [r for r in review if by_key[r["company"], r["period"], r["item"]]["value"] == r["value"]]

    rows, errors, checked = [], [], {"blind": 0, "sample": 0}
    for r in core + extra:
        key = (r["company"], r["period"], r["item"])
        value, status = r["value"], "agents agree"
        if b[(*key, r["report"])]["value"] != value:
            status = "agents differ"
        if key in manual:
            right, comment, sheet = manual[key]
            checked[sheet] += 1
            status = "manually confirmed"
            if right is not None and right != value:
                errors.append([*key, value, right, comment or "cause to be added", sheet])
                value, status = right, "manually corrected"
        rows.append([*key, value, r["report"], r["page"], r["label"], r["code"], status])
    (ROOT / "data/verified").mkdir(exist_ok=True)
    with open(ROOT / "data/verified/figures.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["company", "period", "item", "value", "report", "page", "label",
                                  "code", "status"], *rows])

    n = sum(checked.values())
    with open(ROOT / "data/verified/summary.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["fact", "value"], ["analyst_checked", n], ["analyst_errors", len(errors)],
                                 ["analyst_planned", planned]])
    lines = ["# Extraction accuracy", "",
             "Agreement between AI agents is not accuracy: both agents use the same model and could "
             "misread the same scan in the same way. The two are reported separately.", "",
             "| Measure | Result |", "|---|---|",
             f"| Core figures where agents A and B agree | {core_agree} of {len(core)} |",
             f"| All recorded rows, including check items and FY2024 read twice | {agree} of {len(both)} |",
             f"| Unusual figures re-read by agent C without seeing the values | "
             f"{f'{len(c_match)} of {len(review)} match' if review else 'pending'} |",
             f"| Figures checked by the analyst | {n} of {planned} "
             f"randomly chosen or found by hand |",
             f"| Errors found by the analyst | {len(errors) if n else 'manual check pending'} |",
             *([f"| Time to find 15 figures by hand | {spent} minutes |"] if spent else []), ""]
    if n and not errors:
        lines += [f"No errors in {n} checked figures does not prove an error rate of zero. As a rule of "
                  f"thumb, the true rate could still be up to about {300 / n:.0f}%.", ""]
    if errors:
        lines += ["## Errors", "", "| Company | Period | Item | AI value | Correct value | Cause | Found in |",
                  "|---|---|---|---|---|---|---|",
                  *["| " + " | ".join(f"{x:,}" if isinstance(x, int) else str(x) for x in e) + " |"
                    for e in errors], ""]
    if review:
        lines += ["## Unusual changes and their causes (agent C)", "",
                  "| Company | Period | Item | Prior year (VND bn) | Value (VND bn) | Cause | Page |",
                  "|---|---|---|---|---|---|---|",
                  *[f"| {r['company']} | {r['period']} | {r['item']} | {r['prior_value'] / 1e9:,.1f} | "
                    f"{r['value'] / 1e9:,.1f} | {r['cause']} | {r.get('cause_page') or ''} |"
                    for r in review], ""]
    (ROOT / "outputs/accuracy_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(rows)} figures saved; A/B agree {agree}/{len(both)}; agent C {len(c_match)}/{len(review)}; "
          f"analyst checked {n}, errors {len(errors)}")


if __name__ == "__main__":
    main()
