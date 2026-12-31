"""Step 1a: crawl the four companies' websites and list candidate report links.

Breadth-first crawl, limited to each company's own domain and to pages that look
like investor relations pages. Companies are crawled in parallel; each site gets
at most 3 requests at a time and the crawl stops after TIME_BUDGET seconds.
Nothing is downloaded here.

Output: data/link_candidates.csv  (company, page, link text, url)
        data/crawl_log.csv        (every page requested, HTTP status, seconds)
        Pages left unvisited when time ran out are logged as "not visited".
Usage:  .venv/bin/python src/01_discover_reports.py [DBD DHG IMP TRA]
        Running it for some companies keeps the saved rows of the others.
"""
import csv
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SEEDS = {
    "DBD": ["https://bidiphar.com/nha-dau-tu/",
            "https://bidiphar.com/nghi-quyet-dhdcd-thuong-nien-nam-2026/"],
    "DHG": ["https://dhgpharma.com.vn/vi/bao-cao-tai-chinh"],
    "IMP": ["https://www.imexpharm.com/nha-dau-tu/thong-tin-tai-chinh"],
    "TRA": ["https://traphaco.com.vn/"],
}
PAGE_HINTS = ["co-dong", "codong", "nha-dau-tu", "investor", "shareholder", "bao-cao-tai-chinh",
              "tai-chinh", "quan-he", "cong-bo", "financial", "bctc", "hop-nhat"]
FILE_HINTS = ["tai chinh", "bctc", "financial", "hop nhat", "consolidated", "nghi quyet",
              "bien ban", "dai hoi", "dhdcd", "phat hanh", "chao ban"]
FILE_TYPES = (".pdf", ".zip", ".rar")
MAX_PAGES, MAX_DEPTH, WORKERS_PER_SITE, TIME_BUDGET, TIMEOUT = 60, 4, 3, 45, 20
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-script)"}


def plain(text):
    """Lower-case and strip Vietnamese accents so hints match either spelling."""
    text = unicodedata.normalize("NFD", unquote(text).lower().replace("đ", "d"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def domain(url):
    return urlparse(url).netloc.lower().removeprefix("www.")


def fetch(url):
    start = time.time()
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        return url, r, r.status_code, round(time.time() - start, 1)
    except requests.RequestException as e:
        return url, None, type(e).__name__, round(time.time() - start, 1)


def crawl(company):
    deadline = time.time() + TIME_BUDGET
    level, seen, found, log = list(SEEDS[company]), set(SEEDS[company]), {}, []
    home = {domain(s) for s in level}
    with ThreadPoolExecutor(WORKERS_PER_SITE) as pool:
        for depth in range(MAX_DEPTH + 1):
            following = []
            while level and len(log) < MAX_PAGES and time.time() < deadline:
                batch, level = level[:WORKERS_PER_SITE], level[WORKERS_PER_SITE:]
                for url, r, status, secs in pool.map(fetch, batch):
                    log.append([company, url, status, secs])
                    if r is None or status != 200 or "html" not in r.headers.get("content-type", ""):
                        continue
                    for a in BeautifulSoup(r.content, "html.parser").find_all("a", href=True):
                        link = urldefrag(urljoin(r.url, a["href"].strip()))[0]
                        if not link.startswith("http"):
                            continue
                        text = " ".join(a.get_text(" ").split()) or a.get("title", "")
                        if urlparse(link).path.lower().endswith(FILE_TYPES):
                            words = plain(text + " " + link).replace("-", " ").replace("_", " ")
                            if any(h in words for h in FILE_HINTS):
                                found.setdefault(link, [company, r.url, text, link])
                        elif (domain(link) in home and link not in seen
                              and any(h in plain(link) for h in PAGE_HINTS)):
                            seen.add(link)
                            following.append(link)
            log += [[company, u, "not visited", 0] for u in level]
            level = following
    log += [[company, u, "not visited", 0] for u in level]
    return company, list(found.values()), log


def save(path, header, rows, replaced):
    """Write rows, keeping saved rows of companies that were not crawled this time."""
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            rows = [r for r in list(csv.reader(f))[1:] if r and r[0] not in replaced] + rows
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([header, *rows])


def main():
    wanted = sys.argv[1:] or list(SEEDS)
    rows, log = [], []
    with ThreadPoolExecutor(len(wanted)) as pool:
        for company, found, entries in pool.map(crawl, wanted):
            visited = sum(e[2] == 200 for e in entries)
            skipped = sum(e[2] == "not visited" for e in entries)
            print(f"{company}: {visited} pages read, {skipped} not visited, {len(found)} candidate files")
            rows += found
            log += entries
    save(ROOT / "data/link_candidates.csv", ["company", "page", "text", "url"], rows, wanted)
    save(ROOT / "data/crawl_log.csv", ["company", "url", "status", "seconds"], log, wanted)


if __name__ == "__main__":
    main()
