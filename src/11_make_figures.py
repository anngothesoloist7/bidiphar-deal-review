"""Step 8a: draw the three static figures used in the README and the memo.

Output: docs/img/vote.svg, irr.svg, irr_vi.svg (Vietnamese memo), workflow.svg (numbers from the model)
Usage:  .venv/bin/python src/11_make_figures.py
"""
import csv
from html import escape
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
INK, GREY, LIGHT, RED, MUTED = "#111417", "#8a949c", "#d5dbe0", "#d0201a", "#555d64"


def text(x, y, content, size=14, color=INK, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(content)}</text>')


def save(name, width, height, label, parts):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
           f'aria-label="{escape(label)}" font-family="Arial, Helvetica, sans-serif">'
           f'<rect width="{width}" height="{height}" fill="#ffffff"/>{"".join(parts)}</svg>')
    (ROOT / "docs/img" / name).write_text(svg, encoding="utf-8")


def vote(book):
    a = book["Approval"]
    shares = [a[f"C{r}"].value for r in (5, 6, 7)]
    x, parts = 20, [text(20, 28, "The placement failed by less than one percentage point", 18, weight=700),
                    text(20, 48, "Share of votes, Bidiphar shareholder meeting, 25 April 2026", 13, MUTED)]
    for share, color, name in zip(shares, (INK, RED, GREY), ("For", "Against", None)):
        w = 760 * share
        parts.append(f'<rect x="{x:.1f}" y="66" width="{max(w - 2, 1):.1f}" height="28" rx="4" fill="{color}"/>')
        if name:
            parts.append(text(x + 10, 85, f"{name} {share:.2%}", 14, "#ffffff", weight=700))
        x += w
    parts.append(text(780, 112, f"No opinion {shares[2]:.2%}", 12, MUTED, "end"))
    save("vote.svg", 800, 124, f"For {shares[0]:.2%}, against {shares[1]:.2%}, no opinion {shares[2]:.2%}", parts)


IRR_WORDS = {
    "": ("Two-stage shares just clear the 15% minimum in the base case", "Five-year IRR: low, base and high case", "Minimum",
         "Rejected terms, VND 50,000", "Buying on the exchange", "Two-stage shares, VND 40,000", "Convertible bond"),
    "_vi": ("Cổ phiếu hai đợt vừa đạt mức tối thiểu 15% ở kịch bản cơ sở", "IRR 5 năm: kịch bản thấp, cơ sở và cao", "Tối thiểu",
            "Phương án bị bác, 50.000 đồng", "Mua trên sàn", "Cổ phiếu hai đợt, 40.000 đồng", "Trái phiếu chuyển đổi")}


def irr(book, suffix=""):
    title, subtitle, least, *names = IRR_WORDS[suffix]
    r, minimum = book["Returns"], book["Assumptions"]["B26"].value
    rows = list(zip(names, (5, 6, 7, 8)))
    left, right, low, high = 250, 770, -.10, .30
    X = lambda v: left + (v - low) / (high - low) * (right - left)
    parts = [text(20, 26, title, 17, weight=700),
             text(20, 45, subtitle, 13, MUTED)]
    for tick in (-.10, 0, .10, .20, .30):
        parts.append(f'<line x1="{X(tick):.1f}" x2="{X(tick):.1f}" y1="74" y2="214" stroke="{LIGHT}"/>')
        parts.append(text(X(tick), 231, f"{tick:.0%}", 12, MUTED, "middle"))
    parts.append(f'<line x1="{X(minimum):.1f}" x2="{X(minimum):.1f}" y1="74" y2="214" stroke="{RED}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    parts.append(text(X(minimum), 68, f"{least} {minimum:.0%}", 12, RED, "middle", 700))
    for i, (name, row) in enumerate(rows):
        y, chosen = 96 + i * 34, row == 7
        a, b, c = (r[f"{k}{row}"].value for k in "BCD")
        parts.append(text(20, y + 5, name, 14, weight=700 if chosen else 400))
        parts.append(f'<line x1="{X(a):.1f}" x2="{X(c):.1f}" y1="{y}" y2="{y}" stroke="{INK if chosen else GREY}" stroke-width="2"/>')
        for v in (a, c):
            parts.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="4" fill="#ffffff" stroke="{INK if chosen else GREY}" stroke-width="2"/>')
        parts.append(f'<circle cx="{X(b):.1f}" cy="{y}" r="7" fill="{INK if chosen else GREY}" stroke="#ffffff" stroke-width="2"/>')
        label = text(X(b), y - 11, f"{b:.1%}".replace(".", "," if suffix else "."), 12, anchor="middle", weight=700)
        parts.append(label.replace("<text ", '<text stroke="#ffffff" stroke-width="5" paint-order="stroke" '))
    save(f"irr{suffix}.svg", 800, 242, title, parts)


def workflow():
    stats = {r["fact"]: r["value"] for r in csv.DictReader(open(ROOT / "data/verified/summary.csv"))}
    steps = [("Crawl and download", ["12 filings, 4 companies", "Scans with no text layer"]),
             ("Extract twice", ["Agents A and B work", "without seeing each other"]),
             ("Test and settle", ["Accounting checks; agent C", "re-reads unusual figures"]),
             ("Human check", [f"{stats['analyst_checked']} random figures,", f"{stats['analyst_errors']} errors found"]),
             ("Model and memo", ["20 results recalculated", "with separate code"])]
    parts, w = [text(20, 28, "Every figure is read twice, tested, then sampled by a person", 18, weight=700)], 176
    for i, (title, lines) in enumerate(steps):
        x, human = 20 + i * (w + 20), i == 3
        parts.append(f'<rect x="{x}" y="48" width="{w}" height="92" rx="4" fill="{INK if human else LIGHT}"/>')
        parts.append(text(x + 12, 74, title, 15, "#ffffff" if human else INK, weight=700))
        parts += [text(x + 12, 98 + k * 18, line, 12.5, "#ffffff" if human else INK) for k, line in enumerate(lines)]
        if i < 4:
            parts.append(f'<path d="M{x + w + 5} 88 l8 6 l-8 6" fill="none" stroke="{INK}" stroke-width="2"/>')
    save("workflow.svg", 1000, 156, "Five steps from filings to memo", parts)


if __name__ == "__main__":
    (ROOT / "docs/img").mkdir(parents=True, exist_ok=True)
    book = load_workbook(ROOT / "outputs/model.xlsx", data_only=True)
    vote(book)
    irr(book)
    irr(book, "_vi")
    workflow()
    print("4 figures written to docs/img/")
