"""A small workbook writer that also calculates its own formulas.

Excel recalculates when the file opens. Calculating here as well means previews show numbers,
and errors are caught before anyone opens the file. Supports only what the model uses:
+ - * / ^, comparisons, and SUM AVERAGE MEDIAN MIN MAX ABS IF IRR NPV.
"""
import re
import statistics

import xlsxwriter
from xlsxwriter.utility import xl_cell_to_rowcol, xl_col_to_name

REF = re.compile(r"(?:(?:'([^']+)'|([A-Za-z_]\w*))!)?\$?([A-Z]{1,2})\$?(\d+)(?::\$?([A-Z]{1,2})\$?(\d+))?(?![\w(])")


def flat(args):
    for a in args:
        if isinstance(a, list):
            yield from flat(a)
        elif isinstance(a, (int, float)) and not isinstance(a, bool):
            yield a


def irr(flows):
    flows = list(flat([flows]))
    value = lambda r: sum(c / (1 + r) ** t for t, c in enumerate(flows))
    low, high = -0.99, 10.0
    if value(low) * value(high) > 0:
        raise ValueError("IRR has no solution")
    for _ in range(200):
        mid = (low + high) / 2
        low, high = (mid, high) if value(low) * value(mid) > 0 else (low, mid)
    return mid


FUNCTIONS = {
    "SUM": lambda *a: sum(flat(a)), "AVERAGE": lambda *a: statistics.fmean(flat(a)),
    "MEDIAN": lambda *a: statistics.median(flat(a)), "MIN": lambda *a: min(flat(a)),
    "MAX": lambda *a: max(flat(a)), "ABS": abs, "IRR": irr,
    "NPV": lambda r, *a: sum(c / (1 + r) ** t for t, c in enumerate(flat(a), 1)),
}


class Book:
    def __init__(self):
        self.cells, self.order, self.widths, self.extra, self.cache = {}, [], {}, [], {}

    def sheet(self, name, widths):
        self.order.append(name)
        self.widths[name] = widths

    def put(self, sheet, cell, content, style="text"):
        assert (sheet, cell) not in self.cells, f"{sheet}!{cell} written twice"
        self.cells[sheet, cell] = (content, style)

    def row(self, sheet, row, contents, styles, first="A"):
        start = xl_cell_to_rowcol(f"{first}1")[1]
        for i, content in enumerate(contents):
            if content is not None:
                style = styles if isinstance(styles, str) else styles[i]
                self.put(sheet, f"{xl_col_to_name(start + i)}{row}", content, style)

    def value(self, sheet, cell):
        key = (sheet, cell)
        if key not in self.cache:
            content = self.cells.get(key, (0, ""))[0]
            is_formula = isinstance(content, str) and content.startswith("=")
            self.cache[key] = self.evaluate(sheet, content[1:]) if is_formula else content
        return self.cache[key]

    def evaluate(self, sheet, text):
        def reference(m):
            target = m[1] or m[2] or sheet
            if not m[5]:
                return f"V({target!r},{m[3] + m[4]!r})"
            (r1, c1), (r2, c2) = xl_cell_to_rowcol(m[3] + m[4]), xl_cell_to_rowcol(m[5] + m[6])
            names = [f"{xl_col_to_name(c)}{r + 1}" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
            return f"[V({target!r},n) for n in {names!r}]"
        parts = re.split(r'("[^"]*")', text)
        for i in range(0, len(parts), 2):
            p = REF.sub(reference, parts[i]).replace("^", "**").replace("<>", "!=")
            parts[i] = re.sub(r"(?<![<>!=])=(?!=)", "==", p) if "IF" in p else p
        code = re.sub(r"\bIF\(", "IF_(", "".join(parts))
        scope = {**FUNCTIONS, "V": self.value, "IF_": lambda c, a, b=0: a if c else b}
        return eval(code, {"__builtins__": {}}, scope)

    def save(self, path, styles):
        wb = xlsxwriter.Workbook(path)
        base = {"font_name": "Arial", "font_size": 10, "valign": "vcenter"}
        formats = {k: wb.add_format({**base, **v}) for k, v in styles.items()}
        sheets = {}
        for name in self.order:
            ws = sheets[name] = wb.add_worksheet(name)
            ws.hide_gridlines(2)
            for i, w in enumerate(self.widths[name]):
                ws.set_column(i, i, w)
        for (sheet, cell), (content, style) in self.cells.items():
            if isinstance(content, str) and content.startswith("="):
                sheets[sheet].write_formula(cell, content, formats[style], self.value(sheet, cell))
            else:
                sheets[sheet].write(cell, content, formats[style])
        for sheet, method, args in self.extra:
            getattr(sheets[sheet], method)(*args)
        wb.close()
