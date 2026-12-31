"""Step 3: compare agent A with agent B and run accounting checks. Changes nothing.

Checks
  agree       A and B give the same value
  source      every figure has a report, page and label (a line the statement does not
              have is stored as 0 with the note "no such line")
  restated    FY2024 is the same in the FY2024 and FY2025 reports
  arithmetic  components add up; revenue - COGS = gross profit; liabilities + equity =
              total assets; total resources = total assets; parent profit <= total profit;
              equity and debt below total assets
  jump        change of more than 50% year on year
  unit        value looks 1,000 times too large or small against the previous year

Output: data/facts.db (SQLite), outputs/comparison.csv, outputs/flags.csv
Usage:  .venv/bin/python src/04_compare_agents.py
"""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["agent", "company", "period", "item", "value", "report", "page", "label", "code",
          "unit", "components", "note"]
YEARS = ["FY2023", "FY2024", "FY2025"]


def load():
    rows = []
    for agent in ("a", "b"):
        for path in sorted((ROOT / f"data/extracted/agent_{agent}").glob("*.json")):
            for r in json.loads(path.read_text(encoding="utf-8")):
                rows.append({**{f: r.get(f) for f in FIELDS}, "agent": agent,
                             "components": r.get("components") or []})
    return rows


def save_db(rows):
    with sqlite3.connect(ROOT / "data/facts.db") as db:
        db.execute("DROP TABLE IF EXISTS facts")
        db.execute(f"CREATE TABLE facts ({', '.join(FIELDS)}, "
                   "PRIMARY KEY (agent, company, period, item, report))")
        db.executemany(f"INSERT INTO facts VALUES ({', '.join('?' * len(FIELDS))})",
                       [[json.dumps(r[f], ensure_ascii=False) if f == "components" else r[f]
                         for f in FIELDS] for r in rows])


def checks(rows):
    """Yield (check, agent, company, period, item, detail) for every problem found."""
    by = {(r["agent"], r["company"], r["report"], r["period"], r["item"]): r for r in rows}
    if len(by) != len(rows):
        yield "source", "", "", "", "", "duplicate rows found"
    for (agent, company, report, period, item), r in by.items():
        v = r["value"]
        where = (agent, company, period, item)
        no_line = v == 0 and "no such line" in (r["note"] or "").lower()
        if v is not None and not (r["report"] and r["page"] and (r["label"] or no_line)):
            yield "source", *where, "missing report, page or label"
        if v is None:
            yield "source", *where, f"not found: {r['note']}"
            continue
        if r["components"] and sum(c["value"] or 0 for c in r["components"]) != v:
            yield "arithmetic", *where, "components do not add up"
        if item == "total_assets":
            get = lambda i: (by.get((agent, company, report, period, i)) or {}).get("value")
            tests = [
                ("total resources = total assets", get("total_resources"), v),
                ("liabilities + equity = total assets",
                 None if None in (get("total_liabilities"), get("equity"))
                 else get("total_liabilities") + get("equity"), v),
                ("revenue - COGS = gross profit",
                 None if None in (get("net_revenue"), get("cogs"))
                 else get("net_revenue") - get("cogs"), get("gross_profit"))]
            for name, left, right in tests:
                if left is None or right is None:
                    yield "arithmetic", agent, company, period, name, f"cannot test ({report})"
                elif left != right:
                    yield "arithmetic", agent, company, period, name, f"{left} vs {right} ({report})"
            for i in ("equity", "total_debt"):
                if get(i) is not None and get(i) >= v:
                    yield "arithmetic", agent, company, period, i, "not below total assets"
        if item == "net_profit_parent":
            total = by.get((agent, company, report, period, "net_profit_total"))
            if total and total["value"] is not None and v > total["value"]:
                yield "arithmetic", *where, "parent profit above total profit"
        if period == "FY2024" and report.endswith("FY2025"):
            old = by.get((agent, company, f"{company}_FY2024", period, item))
            if old and old["value"] != v:
                yield "restated", *where, f"{old['value']} in FY2024 report, {v} in FY2025 report"
        before = by.get((agent, company, report, YEARS[YEARS.index(period) - 1], item)) \
            if period in YEARS[1:] else None
        if before and before["value"]:
            ratio = v / before["value"]
            if abs(ratio) > 300 or 0 < abs(ratio) < 1 / 300:
                yield "unit", *where, f"{before['value']} -> {v}"
            elif abs(ratio - 1) > 0.5:
                yield "jump", *where, f"{before['value']} -> {v} ({ratio - 1:+.0%})"


def main():
    rows = load()
    save_db(rows)
    pairs = {}
    for r in rows:
        pairs.setdefault((r["company"], r["period"], r["item"], r["report"]), {})[r["agent"]] = r
    out = []
    for key, p in sorted(pairs.items()):
        a, b = p.get("a"), p.get("b")
        status = "only one agent" if not (a and b) else \
            "agree" if a["value"] == b["value"] else "DIFFER"
        page = "" if not (a and b) or a["page"] == b["page"] else "page differs"
        out.append([*key, a and a["value"], b and b["value"], (a or b)["page"], status, page])
    flags = sorted(set(checks(rows)), key=lambda f: [str(x) for x in f])

    (ROOT / "outputs").mkdir(exist_ok=True)
    with open(ROOT / "outputs/comparison.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["company", "period", "item", "report", "agent_a", "agent_b",
                                  "page", "status", "page_check"], *out])
    with open(ROOT / "outputs/flags.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["check", "agent", "company", "period", "item", "detail"], *flags])

    agree = sum(o[7] == "agree" for o in out)
    print(f"{agree} of {len(out)} figures agree between A and B")
    for o in out:
        if o[7] != "agree" or o[8]:
            print("  ", *o)
    print(f"{len(flags)} flags")
    for flag in flags:
        print("  ", *flag)


if __name__ == "__main__":
    main()
