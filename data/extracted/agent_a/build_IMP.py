"""Agent A: build IMP.json from figures read by eye from data/pages/IMP_*/pNN.png."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("IMP.json")
rows = []


def n(s):
    return int(s.replace(".", ""))


def add(period, item, value, report, page, label, code, components=(), note=""):
    rows.append(dict(company="IMP", period=period, item=item, value=value, report=report, page=page,
                     label=label, code=code, unit="VND", components=list(components), note=note))


BRACKETS = "Printed in brackets (outflow); stored as a positive number."
NO_PARENT = ("No separate line for parent shareholders (61); profit after tax (60) used because the "
             "report shows no minority interest.")
NO_ASSOC = "no such line in the income statement"
SINGLE = "IMP has no subsidiaries; its single set of statements is used."

# item, statement, label, code, note. Multi-line items have a list of (label, code).
SPEC = [
    ("net_revenue", "IS", "Doanh thu thuần về bán hàng", "10", SINGLE),
    ("cogs", "IS", "Giá vốn hàng bán", "11", ""),
    ("selling_admin_expense", "IS", [("Chi phí bán hàng", "25"), ("Chi phí quản lý doanh nghiệp", "26")], "25+26", ""),
    ("profit_before_tax", "IS", "Lợi nhuận kế toán trước thuế", "50", ""),
    ("net_profit_parent", "IS", "Lợi nhuận thuần sau thuế TNDN", "60", NO_PARENT),
    ("cash_and_deposits", "BS1", [("Tiền và các khoản tương đương tiền", "110"), ("Đầu tư nắm giữ đến ngày đáo hạn", "123")], "110+123", ""),
    ("trade_receivables", "BS1", "Phải thu của khách hàng", "131", "Before provision; provision is a separate line (137)."),
    ("inventory", "BS1", "Hàng tồn kho", "140", "Net of provision (149)."),
    ("total_assets", "BS2", "TỔNG TÀI SẢN", "270", ""),
    ("trade_payables", "BS3", "Phải trả người bán", "311", ""),
    ("total_debt", "BS3", [("Vay ngắn hạn", "320"), ("Vay dài hạn", "338")], "320+338", ""),
    ("equity", "BS3", "VỐN CHỦ SỞ HỮU", "400", "No minority interest line is shown."),
    ("depreciation_amortization", "CF", "Khấu hao và phân bổ", "02", ""),
    ("operating_cash_flow", "CF", "Lưu chuyển tiền thuần từ các hoạt động kinh doanh", "20", ""),
    ("capex", "CF", "Tiền chi mua sắm tài sản cố định", "21", BRACKETS),
    ("gross_profit", "IS", "Lợi nhuận gộp", "20", ""),
    ("share_of_associates", "IS", "", "", NO_ASSOC),
    ("net_profit_total", "IS", "Lợi nhuận thuần sau thuế TNDN", "60", ""),
    ("total_liabilities", "BS3", "NỢ PHẢI TRẢ", "300", ""),
    ("total_resources", "BS3", "TỔNG NGUỒN VỐN", "440", ""),
]
PAGES = {
    "IMP_FY2025": dict(BS1=10, BS2=11, BS3=12, IS=13, CF=14),
    "IMP_FY2024": dict(BS1=9, BS2=10, BS3=11, IS=12, CF=13),
}
# One line per SPEC item, in the same order; "-" = printed dash, "absent" = no such line.
VALUES = {
    ("IMP_FY2025", "FY2025"): """2.441.085.482.086
1.439.521.365.889
378.319.050.089 160.809.618.517
446.247.738.093
349.138.023.396
189.193.228.415 212.102.279.452
327.745.841.927
677.715.255.584
2.782.634.485.220
80.782.812.173
112.779.232.151 100.000.000.000
2.306.522.178.891
104.717.914.773
54.171.220.017
26.878.929.585
1.001.564.116.197
absent
349.138.023.396
476.112.306.329
2.782.634.485.220""",
    ("IMP_FY2025", "FY2024"): """2.205.119.938.413
1.349.562.785.723
312.128.895.184 128.270.026.259
404.192.934.555
320.862.393.082
161.983.318.837 142.000.000.000
338.511.953.567
705.082.185.428
2.504.776.666.933
77.043.981.904
86.121.678.048 -
2.183.119.168.600
105.636.226.909
216.267.565.018
96.770.733.614
855.557.152.690
absent
320.862.393.082
321.657.498.333
2.504.776.666.933""",
    ("IMP_FY2024", "FY2024"): """2.205.119.938.413
1.349.562.785.723
312.128.895.184 128.270.026.259
404.192.934.555
320.862.393.082
161.983.318.837 142.000.000.000
338.511.953.567
705.082.185.428
2.504.776.666.933
77.043.981.904
86.121.678.048 absent
2.183.119.168.600
105.636.226.909
216.267.565.018
96.770.733.614
855.557.152.690
absent
320.862.393.082
321.657.498.333
2.504.776.666.933""",
    ("IMP_FY2024", "FY2023"): """1.994.036.910.377
1.183.501.179.178
309.885.867.749 119.602.910.146
377.272.934.101
299.556.005.542
106.200.569.241 93.000.000.000
256.814.120.627
699.445.523.731
2.392.615.157.119
70.504.681.886
49.421.829.063 absent
2.084.578.943.585
82.642.281.566
-39.534.839.624
63.529.641.231
810.535.731.199
absent
299.556.005.542
308.036.213.534
2.392.615.157.119""",
}
ZERO = {"-": "Vay dài hạn (338) is printed as '-'; counted as 0.",
        "absent": "No long-term borrowings line (338) and no long-term liabilities section in this report; counted as 0."}

for (report, period), text in VALUES.items():
    lines = text.splitlines()
    assert len(lines) == len(SPEC)
    for (item, stmt, label, code, note), line in zip(SPEC, lines):
        page = PAGES[report][stmt]
        parts = line.split()
        if isinstance(label, list):
            assert len(parts) == len(label)
            comps = []
            for (lb, cd), p in zip(label, parts):
                if p in ZERO:
                    note = ZERO[p]
                comps.append(dict(label=lb, code=cd, page=page, value=0 if p in ZERO else n(p)))
            add(period, item, sum(c["value"] for c in comps), report, page,
                " + ".join(lb for lb, _ in label), code, comps, note)
        else:
            add(period, item, 0 if line == "absent" else n(line), report, page, label, code, (), note)
        if item == "operating_cash_flow" and line.startswith("-"):
            rows[-1]["note"] = "Printed in brackets (net outflow); negative sign kept."

C99 = "Report follows Circular 99/2025/TT-BTC; cumulative column (LŨY KẾ TỪ ĐẦU NĂM)."
Q3 = {
    "9M2026": ("1.652.090.382.216", "259.910.736.331", "Năm nay"),
    "9M2025": ("1.800.306.470.770", "241.648.454.978", "Năm trước"),
}
for period, (rev, npat, col) in Q3.items():
    base = f"{C99} Column: {col}."
    add(period, "net_revenue", n(rev), "IMP_Q3_2026", 9, "Doanh thu thuần về bán hàng và cung cấp dịch vụ", "10", (), f"{base} {SINGLE}")
    add(period, "net_profit_parent", n(npat), "IMP_Q3_2026", 9, "Lợi nhuận sau thuế TNDN", "60", (), f"{base} {NO_PARENT}")
    add(period, "share_of_associates", 0, "IMP_Q3_2026", 9, "", "", (), f"{NO_ASSOC}. {base} Code 24 is now interest expense.")
    add(period, "net_profit_total", n(npat), "IMP_Q3_2026", 9, "Lợi nhuận sau thuế TNDN", "60", (), base)

OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
assert len(json.loads(OUT.read_text(encoding="utf-8"))) == 88
print(f"{OUT.name}: {len(rows)} rows")
