"""Step 1b: download every file in data/sources.csv and check that it is usable.

Files download in parallel (at most 3 at a time per website). A run stops after
TIME_BUDGET seconds; run it again to continue unfinished files where they stopped.
A file already on disk is kept unless --force is given.

Output: data/raw/<file>.pdf
        data/download_log.csv  (size, SHA-256, pages, pages with a text layer)
Usage:  .venv/bin/python src/02_download_reports.py [--force]
"""
import csv
import hashlib
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from threading import Semaphore
from urllib.parse import urlparse

import pypdfium2 as pdfium
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-script)"}
SITE_LIMIT = defaultdict(lambda: Semaphore(3))
TIME_BUDGET, MAX_ATTEMPTS = 60, 12


def download(row, force, deadline):
    """Stream to <file>.part and resume from there if the connection drops."""
    path = RAW / row["file"]
    part = path.with_suffix(".part")
    if path.exists() and not force:
        return "kept"
    with SITE_LIMIT[urlparse(row["url"]).netloc]:
        for attempt in range(MAX_ATTEMPTS):
            if time.time() > deadline:   # never treat an unfinished file as complete
                return "PARTIAL: time ran out"
            done = part.stat().st_size if part.exists() else 0
            headers = {**HEADERS, **({"Range": f"bytes={done}-"} if done else {})}
            try:
                with requests.get(row["url"], headers=headers, timeout=(10, 15), stream=True) as r:
                    if r.status_code == 416:      # nothing left to send
                        break
                    r.raise_for_status()
                    resumed = r.status_code == 206
                    total = int(r.headers.get("content-length", 0)) + (done if resumed else 0)
                    with open(part, "ab" if resumed else "wb") as f:
                        for chunk in r.iter_content(65536):
                            f.write(chunk)
                            if time.time() > deadline:
                                return f"PARTIAL: {f.tell() / 1e6:.1f} of {total / 1e6:.1f} MB"
                if not total or part.stat().st_size >= total:
                    break
            except requests.RequestException as e:
                error = type(e).__name__
                time.sleep(1)
        else:
            return f"FAILED: {error}"
    with open(part, "rb") as f:
        if f.read(4) != b"%PDF":
            part.unlink()
            return "FAILED: not a PDF"
    part.rename(path)
    return "downloaded"


def inspect(path):
    """Page count and number of pages with real text (0 means a scan)."""
    pdf = pdfium.PdfDocument(path)
    with_text = sum(len(page.get_textpage().get_text_bounded().strip()) > 200 for page in pdf)
    return len(pdf), with_text


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    with open(ROOT / "data/sources.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:  # create the per-site limits before threads start
        SITE_LIMIT[urlparse(row["url"]).netloc]
    deadline = time.time() + TIME_BUDGET
    with ThreadPoolExecutor(8) as pool:
        statuses = list(pool.map(lambda r: download(r, "--force" in sys.argv, deadline), rows))

    log = []
    for row, status in zip(rows, statuses):
        path = RAW / row["file"]
        size = sha = pages = text = ""
        if path.exists():
            data = path.read_bytes()
            size, sha = len(data), hashlib.sha256(data).hexdigest()
            try:
                pages, text = inspect(path)
            except pdfium.PdfiumError:
                status = "FAILED: cannot open"
        log.append([row["file"], status, size, pages, text, sha,
                    datetime.now().isoformat(timespec="seconds")])
        print(f"{row['file']:<28}{status:<30} pages={pages} with_text={text}")
    with open(ROOT / "data/download_log.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["file", "status", "bytes", "pages", "pages_with_text",
                                  "sha256", "checked_at"], *log])
    if any(s[1].startswith(("FAILED", "PARTIAL")) for s in log):
        sys.exit("Some files are incomplete. Run again to resume, or download them by hand into data/raw/.")


if __name__ == "__main__":
    main()
