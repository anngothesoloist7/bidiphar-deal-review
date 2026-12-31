# Extraction task (same text for agent A and agent B)

You read scanned Vietnamese financial statements and record figures exactly as printed.

**Inputs:** page images `data/pages/<REPORT>/pNN.png`, where NN is the PDF page number, for the
reports `<COMPANY>_FY2025`, `<COMPANY>_FY2024` and `<COMPANY>_Q3_2026`. `overview.png` shows
thumbnails; use it to find the statements, never to read figures.
If a page is missing, run `.venv/bin/python src/03_render_pages.py <REPORT> --pages 1-20`.

**Independence:** write only your own output file. Do not open the other agent's folder,
`data/verified/`, `outputs/`, or any news source. If you have doubts, record them in `note`.

## What to record
From each audited annual report, both columns (current and prior year):
- the 15 items defined in CLAUDE.md
- check items: `gross_profit` (20), `share_of_associates` (24), `net_profit_total` (60),
  `total_liabilities` (300), `total_resources` (440)

From the Q3 2026 report, both nine-month columns (Luy ke 9T), never the single-quarter columns:
- `net_revenue`, `net_profit_parent`, and check items `share_of_associates`, `net_profit_total`

FY2024 therefore appears twice: once from each annual report. Record both.

## Rules
- Read the item's row label and code, then the column header, then every digit group.
- Full VND integers. If the report prints thousands or millions, convert and say so in `unit`.
- Costs and capex are positive numbers. Operating cash flow and share_of_associates keep their sign.
- Items made of several lines: put each line in `components`; `value` is their sum.
- A line that is absent or shown as "-" counts as 0 inside a sum, with a note. An item that cannot
  be found is `null` with a reason in `note`. Never infer a figure from other figures.
- If profit attributable to the parent has no line of its own, use profit after tax only when the
  report shows no minority interest, and say so in `note`.

- Consolidated statements are required when a company has subsidiaries. If it has none (DHG, IMP),
  its single set of statements is the right one; say so once in a `note`.
- `share_of_associates`: if the income statement has no such line, record 0 with the note
  "no such line in the income statement", and use the income statement page as `page`.
- Q3 2026 reports may follow Circular 99 with new codes. Match on the label.
- If the balance sheet shows a minority interest (loi ich co dong khong kiem soat, 429), also record
  `minority_interest` for each annual column. This adds 4 rows.
- A column marked "Trinh bay lai" or "Phan loai lai" is restated: record it as printed and note it.

## Output
JSON list, one object per figure:
{"company": "DBD", "period": "FY2025", "item": "net_revenue", "value": 123, "report": "DBD_FY2025",
 "page": 8, "label": "exact Vietnamese label", "code": "10", "unit": "VND",
 "components": [{"label": "...", "code": "...", "page": 8, "value": 123}], "note": ""}
`period` is FY2023, FY2024, FY2025, 9M2025 or 9M2026. `components` is [] for single-line items.
Build the file with a JSON parser and confirm it loads: 80 annual rows + 8 nine-month rows = 88
(92 with a minority interest). Save the script that builds the file next to it as `build_<COMPANY>.py`,
with paths relative to the script, never absolute.
