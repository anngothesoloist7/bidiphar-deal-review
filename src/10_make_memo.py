"""Step 7: fill the memo template with numbers from the model and make the PDF.

Edit the words in src/memo_template.md. Numbers are written as {{Sheet!Cell|format}} or
{{fact:name|format}}, so the memo cannot disagree with the model.

Output: outputs/memo.md and memo.pdf (English), memo_vi.md and memo_vi.pdf (Vietnamese).
        Vietnamese words are in src/memo_template_vi.md; both versions use the same numbers.
        The PDFs need Google Chrome.
Usage:  .venv/bin/python src/10_make_memo.py
"""
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
import pypdfium2 as pdfium
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
CHROME = [shutil.which("google-chrome"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
FORMATS = {
    "": str, "int": "{:,.0f}".format, "x": "{:.1f}x".format,
    "pct": "{:.1%}".format, "pct0": "{:.0%}".format, "pct2": "{:.2%}".format,
    "abspct": lambda v: f"{abs(v):.1%}", "abspct0": lambda v: f"{abs(v):.0%}",
    "bn0": lambda v: f"{v / 1e9:,.0f}", "absbn": lambda v: f"{abs(v) / 1e9:,.0f}",
    "k": lambda v: f"{round(v, -2):,.0f}",
}
CSS = """
@page { size: A4; margin: 12mm 15mm; }
body { font: 9pt/1.34 Arial, sans-serif; color: #1a1a1a; margin: 0; }
h1 { font-size: 14pt; color: #1F3A5F; margin: 0 0 3px; }
h2 { font-size: 10pt; color: #1F3A5F; margin: 8px 0 3px; border-bottom: 1px solid #b9c7d8; break-after: avoid; }
p { margin: 3px 0; } ul, ol { margin: 3px 0; padding-left: 20px; } li { margin: 1px 0; }
table { border-collapse: collapse; width: 100%; margin: 4px 0; break-inside: avoid; }
th { background: #1F3A5F; color: #fff; text-align: left; } th, td { padding: 2px 6px; border-bottom: 1px solid #d5dde6; }
td:not(:first-child), th:not(:first-child) { text-align: right; }
.fig svg { width: 100%; height: auto; display: block; margin: 4px 0; }
.kpi td:first-child { width: 42%; }
.steps td:first-child { width: 19%; } .steps td:nth-child(2) { width: 29%; }
.kpi td:not(:first-child), .kpi th:not(:first-child) { text-align: left; }
"""


def make(language, suffix, title):
    book = load_workbook(ROOT / "outputs/model.xlsx", data_only=True)
    facts = {r["fact"]: r["value"] for name in ("data/deal_facts.csv", "data/verified/summary.csv")
             for r in csv.DictReader(open(ROOT / name, encoding="utf-8"))}

    def fill(m):
        source, _, style = m[1].partition("|")
        if source.startswith("fact:"):
            value = float(facts[source[5:]])
        else:
            sheet, cell = source.split("!")
            value = book[sheet][cell].value
        if value is None or (style and not isinstance(value, (int, float))):
            sys.exit(f"No usable value for {m[0]}")
        shown = FORMATS[style](value)
        # Vietnamese writes 40.000 and 15,3%.
        return shown.translate(str.maketrans(",.", ".,")) if language == "vi" and style else shown

    template = (ROOT / f"src/memo_template{suffix}.md").read_text(encoding="utf-8")
    text, count = re.subn(r"\{\{(.+?)\}\}", fill, template)
    figure = re.compile(r"\[\[(.+?)\]\]")
    (ROOT / f"outputs/memo{suffix}.md").write_text(figure.sub(r"![IRR](../docs/img/\1)", text), encoding="utf-8")
    text = figure.sub(lambda m: '<div class="fig">' + (ROOT / "docs/img" / m[1]).read_text(encoding="utf-8") + "</div>", text)
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    body = re.sub(r"<table>(?=\s*<thead>\s*<tr>\s*<th[^>]*>(?:Improvement|Cải tiến))", '<table class="kpi">', body)
    body = re.sub(r"<table>(?=\s*<thead>\s*<tr>\s*<th[^>]*>(?:Step|Bước))", '<table class="kpi steps">', body)

    chrome = next((c for c in CHROME if c and Path(c).exists()), None)
    if not chrome:
        sys.exit("Text written. Google Chrome was not found, so no PDF was made.")
    with tempfile.TemporaryDirectory() as tmp:
        page, pdf = Path(tmp) / "memo.html", ROOT / f"outputs/memo{suffix}.pdf"
        page.write_text(f"<!doctype html><html lang='{language}'><meta charset='utf-8'><title>{title}</title>"
                        f"<style>{CSS if language == 'en' else CSS.replace('9pt/1.34', '8.7pt/1.31')}</style><body>{body}</body></html>", encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profile",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()],
                       check=True, capture_output=True, timeout=50)
    print(f"memo{suffix}: {count} numbers filled from the model, {len(pdfium.PdfDocument(pdf))} pages")


if __name__ == "__main__":
    make("en", "", "Bidiphar investment memo")
    make("vi", "_vi", "Báo cáo đầu tư Bidiphar")
