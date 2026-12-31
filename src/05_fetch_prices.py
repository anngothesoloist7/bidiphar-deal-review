"""Step 5a: download one year of daily closing prices and cross-check two sources.

Sources: VNDIRECT (main) and DNSE (check). Prices are stored in VND per share.
VNDIRECT gives the traded close and a close adjusted for dividends and splits; DNSE
gives adjusted closes, so the check compares adjusted with adjusted.

Output: data/prices.csv          daily prices, both sources, difference
        data/price_summary.csv   latest close, averages, traded value per company
Usage:  .venv/bin/python src/05_fetch_prices.py [--end 2026-12-31]
"""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SYMBOLS = ["DBD", "DHG", "IMP", "TRA"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-script)"}
VIETNAM = timezone(timedelta(hours=7))


def vndirect(symbol, start, end):
    r = requests.get("https://api-finfo.vndirect.com.vn/v4/stock_prices", headers=HEADERS, timeout=20,
                     params={"sort": "date:desc", "size": 400,
                             "q": f"code:{symbol}~date:gte:{start}~date:lte:{end}"})
    r.raise_for_status()
    return {d["date"]: d for d in r.json()["data"]}


def dnse(symbol, start, end):
    stamp = lambda d: int(datetime.combine(d, datetime.min.time(), VIETNAM).timestamp())
    r = requests.get("https://services.entrade.com.vn/chart-api/v2/ohlcs/stock", headers=HEADERS,
                     timeout=20, params={"symbol": symbol, "resolution": "1D", "from": stamp(start),
                                         "to": stamp(end + timedelta(days=1))})
    r.raise_for_status()
    j = r.json()
    return {datetime.fromtimestamp(t, VIETNAM).date().isoformat(): c for t, c in zip(j["t"], j["c"])}


def fetch(job):
    symbol, start, end = job
    return symbol, vndirect(symbol, start, end), dnse(symbol, start, end)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--end", type=date.fromisoformat, default=date.today())
    end = parser.parse_args().end
    start = end - timedelta(days=365)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(fetch, [(s, start, end) for s in SYMBOLS]))

    daily, summary = [], []
    for symbol, main_source, check in results:
        days = sorted(main_source)
        for d in days:
            m = main_source[d]
            other = check.get(d)
            gap = "" if other is None else round((m["adClose"] / other - 1) * 100, 2)
            daily.append([symbol, d, round(m["close"] * 1000), round(m["adClose"] * 1000),
                          "" if other is None else round(other * 1000), gap,
                          int(m["nmVolume"] + m["ptVolume"]), int(m["nmValue"] + m["ptValue"])])
        rows = [r for r in daily if r[0] == symbol]
        mean = lambda values: round(sum(values) / len(values))
        checked = [abs(r[5]) for r in rows if r[5] != ""]
        summary.append([symbol, rows[-1][1], rows[-1][2], mean([r[2] for r in rows[-20:]]),
                        mean([r[2] for r in rows[-60:]]), min(r[2] for r in rows),
                        max(r[2] for r in rows), mean([r[7] for r in rows[-60:]]),
                        len(checked), sum(g > 0.5 for g in checked)])
        print(f"{symbol}: close {rows[-1][2]:,} on {rows[-1][1]}; 60-day average {summary[-1][4]:,}; "
              f"{len(checked)} days checked, {summary[-1][9]} differ by more than 0.5%")

    def write(name, header, rows):
        with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([header, *rows])
    write("prices.csv", ["symbol", "date", "close", "adjusted_close", "dnse_adjusted_close",
                         "difference_pct", "volume", "value_vnd"], daily)
    write("price_summary.csv", ["symbol", "date", "close", "average_20d", "average_60d", "low_1y",
                                "high_1y", "average_daily_value_60d", "days_checked",
                                "days_differing"], summary)


if __name__ == "__main__":
    main()
