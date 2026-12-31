"""Step 2a: turn PDF pages into images, because the filings are scans with no text.

Output: data/pages/<report>/p01.png ...  (file number = PDF page number)
        data/pages/<report>/overview.png (thumbnails, to find the statements)
Usage:  .venv/bin/python src/03_render_pages.py DBD_FY2025 [DBD_FY2024 ...] [--pages 1-16]
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LONG_SIDE = 1560          # pixels; enough to read the figures
THUMB, COLUMNS = (300, 424), 6


def render(job):
    name, first, last = job
    pdf = pdfium.PdfDocument(ROOT / f"data/raw/{name}.pdf")
    folder = ROOT / "data/pages" / name
    folder.mkdir(parents=True, exist_ok=True)
    last = min(last, len(pdf))
    thumbs = []
    for number in range(first, last + 1):
        page = pdf[number - 1]
        image = page.render(scale=LONG_SIDE / max(page.get_size())).to_pil().convert("L")
        image.save(folder / f"p{number:02d}.png")
        image.thumbnail(THUMB)
        thumbs.append(image)
    rows = -(-len(thumbs) // COLUMNS)
    sheet = Image.new("L", (THUMB[0] * COLUMNS, THUMB[1] * rows), 255)
    for i, t in enumerate(thumbs):
        sheet.paste(t, (i % COLUMNS * THUMB[0], i // COLUMNS * THUMB[1]))
    sheet.save(folder / "overview.png")
    return f"{name}: pages {first}-{last} of {len(pdf)}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reports", nargs="+")
    parser.add_argument("--pages", default="1-16")
    args = parser.parse_args()
    first, last = map(int, args.pages.split("-"))
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(render, [(r, first, last) for r in args.reports]):
            print(line)


if __name__ == "__main__":
    main()
