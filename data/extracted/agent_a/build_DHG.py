"""Build DHG.json (agent A). Figures typed from page images data/pages/DHG_*/pNN.png."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("DHG.json")
rows = []


def n(s):
    return int(s.replace(".", ""))


def add(period, item, value, report, page, label, code, comp=(), note=""):
    rows.append(dict(company="DHG", period=period, item=item, value=value, report=report, page=page,
                     label=label, code=code, unit="VND", components=list(comp), note=note))


BR = "Printed in brackets; stored as a positive number."
SINGLE = "DHG has no subsidiaries: its single set of statements is used. "
NOPARENT = ("No separate line for profit attributable to the parent (61). Profit after tax (60) used: "
            "the report shows no minority interest.")
NOASSOC = "no such line in the income statement"
DEBT = "No long-term borrowings line (338) in the balance sheet; counted as 0."

# item -> (page, label or [(label, code)], code, note, current column, prior column)
FY25 = {
    "net_revenue": (10, "Doanh thu thuần về bán hàng và cung cấp dịch vụ (10=01-02)", "10", SINGLE.strip(),
                    "5.266.962.684.050", "4.884.867.655.092"),
    "cogs": (10, "Giá vốn hàng bán", "11", "", "2.760.593.928.931", "2.747.101.521.942"),
    "selling_admin_expense": (10, [("Chi phí bán hàng", "25"), ("Chi phí quản lý doanh nghiệp", "26")], "25+26", "",
                              "1.157.316.021.444 396.384.204.006", "904.667.099.165 312.823.418.686"),
    "profit_before_tax": (10, "Tổng lợi nhuận kế toán trước thuế (50=30+40)", "50", "",
                          "986.599.267.177", "904.484.566.816"),
    "net_profit_parent": (10, "Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52)", "60", NOPARENT,
                          "852.354.107.582", "778.920.119.960"),
    "cash_and_deposits": (7, [("Tiền và các khoản tương đương tiền", "110"), ("Đầu tư nắm giữ đến ngày đáo hạn", "123")],
                          "110+123", "", "129.895.664.996 2.024.000.000.000", "62.857.547.612 2.745.000.000.000"),
    "trade_receivables": (7, "Phải thu ngắn hạn của khách hàng", "131",
                          "Before provision; provision is a separate line (137).", "615.182.622.035", "556.907.648.937"),
    "inventory": (7, "Hàng tồn kho", "140", "Net of provision (149).", "1.024.618.562.192", "1.115.429.265.990"),
    "total_assets": (8, "TỔNG CỘNG TÀI SẢN (270=100+200)", "270", "", "5.173.881.628.997", "5.959.243.276.265"),
    "trade_payables": (9, "Phải trả người bán ngắn hạn", "311", "", "391.630.655.164", "167.297.346.734"),
    "total_debt": (9, [("Vay ngắn hạn", "320")], "320", DEBT, "-", "649.913.916.414"),
    "equity": (9, "VỐN CHỦ SỞ HỮU", "400", "No minority interest line is shown.", "4.137.265.175.952", "4.094.755.097.969"),
    "depreciation_amortization": (11, "Khấu hao tài sản cố định và bất động sản đầu tư", "02",
                                  "Includes depreciation of investment property.", "119.007.964.694", "169.695.469.422"),
    "operating_cash_flow": (11, "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "20", "",
                            "1.212.967.705.385", "1.317.583.405.328"),
    "capex": (11, "Tiền chi mua sắm, xây dựng tài sản cố định và các tài sản dài hạn khác", "21", BR,
              "31.136.402.852", "88.704.714.502"),
    "gross_profit": (10, "Lợi nhuận gộp về bán hàng và cung cấp dịch vụ (20=10-11)", "20", "",
                     "2.506.368.755.119", "2.137.766.133.150"),
    "share_of_associates": (10, "", "", NOASSOC, "0", "0"),
    "net_profit_total": (10, "Lợi nhuận sau thuế thu nhập doanh nghiệp (60=50-51-52)", "60", "",
                         "852.354.107.582", "778.920.119.960"),
    "total_liabilities": (9, "NỢ PHẢI TRẢ", "300", "", "1.036.616.453.045", "1.864.488.178.296"),
    "total_resources": (9, "TỔNG CỘNG NGUỒN VỐN (440=300+400)", "440", "", "5.173.881.628.997", "5.959.243.276.265"),
}
FY24 = {
    "net_revenue": (11, "Doanh thu thuần về bán hàng", "10", SINGLE.strip(), "4.884.867.655.092", "5.015.395.040.721"),
    "cogs": (11, "Giá vốn hàng bán", "11", BR, "2.747.101.521.942", "2.671.849.997.386"),
    "selling_admin_expense": (11, [("Chi phí bán hàng", "25"), ("Chi phí quản lý doanh nghiệp", "26")], "25+26", BR,
                              "904.667.099.165 312.823.418.686", "978.424.470.755 312.839.173.012"),
    "profit_before_tax": (11, "Tổng lợi nhuận kế toán trước thuế", "50", "", "904.484.566.816", "1.159.174.385.084"),
    "net_profit_parent": (11, "Lợi nhuận thuần sau thuế thu nhập doanh nghiệp", "60", NOPARENT,
                          "778.920.119.960", "1.050.662.658.695"),
    "cash_and_deposits": (9, [("Tiền", "110"), ("Đầu tư nắm giữ đến ngày đáo hạn", "123")], "110+123",
                          "Line 110 is labelled 'Tiền' only: no cash equivalents.",
                          "62.857.547.612 2.745.000.000.000", "94.134.026.358 2.230.000.000.000"),
    "trade_receivables": (9, "Phải thu ngắn hạn của khách hàng", "131",
                          "Before provision; provision is a separate line (137).", "556.907.648.937", "564.316.568.263"),
    "inventory": (9, "Hàng tồn kho", "140", "Net of provision (149).", "1.115.429.265.990", "1.534.636.314.655"),
    "total_assets": (9, "TỔNG CỘNG TÀI SẢN", "270", "", "5.959.243.276.265", "6.110.474.220.572"),
    "trade_payables": (10, "Phải trả người bán ngắn hạn", "311", "", "167.297.346.734", "217.976.497.330"),
    "total_debt": (10, [("Vay ngắn hạn", "320")], "320", DEBT, "649.913.916.414", "572.164.547.560"),
    "equity": (10, "VỐN CHỦ SỞ HỮU", "400", "No minority interest line is shown.", "4.094.755.097.969", "4.852.934.674.270"),
    "depreciation_amortization": (12, "Khấu hao và hao mòn tài sản cố định (“TSCĐ”) và bất động sản đầu tư", "02",
                                  "Includes depreciation of investment property.", "169.695.469.422", "88.703.980.639"),
    "operating_cash_flow": (12, "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "20", "",
                            "1.317.583.405.328", "240.171.214.767"),
    "capex": (12, "Tiền chi để mua sắm, xây dựng TSCĐ và tài sản dài hạn khác", "21", BR,
              "88.704.714.502", "486.342.533.930"),
    "gross_profit": (11, "Lợi nhuận gộp về bán hàng", "20", "", "2.137.766.133.150", "2.343.545.043.335"),
    "share_of_associates": (11, "", "", NOASSOC, "0", "0"),
    "net_profit_total": (11, "Lợi nhuận thuần sau thuế thu nhập doanh nghiệp", "60", "",
                         "778.920.119.960", "1.050.662.658.695"),
    "total_liabilities": (10, "NỢ PHẢI TRẢ", "300", "", "1.864.488.178.296", "1.257.539.546.302"),
    "total_resources": (10, "TỔNG CỘNG NGUỒN VỐN", "440", "", "5.959.243.276.265", "6.110.474.220.572"),
}

for report, table, periods in (("DHG_FY2025", FY25, ("FY2025", "FY2024")), ("DHG_FY2024", FY24, ("FY2024", "FY2023"))):
    for k, period in enumerate(periods):
        for item, (page, label, code, note, *cols) in table.items():
            parts = cols[k].split()
            if isinstance(label, list):
                assert len(parts) == len(label), (report, period, item)
                values = [0 if p == "-" else n(p) for p in parts]
                comp = [dict(label=l, code=c, page=page, value=v) for (l, c), v in zip(label, values)]
                if "-" in parts:
                    note = "Short-term borrowings printed as '-'; counted as 0. " + note
                add(period, item, sum(values), report, page, " + ".join(l for l, _ in label), code, comp, note)
            else:
                assert len(parts) == 1, (report, period, item)
                add(period, item, n(parts[0]), report, page, label, code, (), note)

Q = "DHG_Q3_2026"
NPT = "Lợi nhuận sau thuế thu nhập doanh nghiệp"
for period, date, rev, npat in (("9M2026", "30.09.2026", "3.584.485.515.609", "712.841.044.401"),
                                ("9M2025", "30.09.2025", "3.524.490.878.538", "712.778.990.012")):
    col = f"Column 'Kỳ 9 tháng kết thúc ngày {date}'. "
    if period == "9M2025":
        col += ("Note 3 (page 9) says comparatives were re-presented for Circular 99; "
                "the lines it lists are balance sheet lines only. ")
    add(period, "net_revenue", n(rev), Q, 6, "Doanh thu thuần về bán hàng và cung cấp dịch vụ", "10", (),
        (col + SINGLE).strip())
    add(period, "net_profit_parent", n(npat), Q, 6, NPT, "60", (), col + NOPARENT)
    add(period, "share_of_associates", 0, Q, 6, "", "", (),
        NOASSOC + ". " + col + "Code 24 here is interest expense (Circular 99 layout).")
    add(period, "net_profit_total", n(npat), Q, 6, NPT, "60", (), col.strip())

OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

# Reload and check
R = json.loads(OUT.read_text(encoding="utf-8"))
assert len(R) == 88, len(R)
D = {(r["report"], r["period"], r["item"]): r for r in R}
assert len(D) == 88
print("rows", len(R), "null", sum(r["value"] is None for r in R))
for rep, per in dict.fromkeys((r["report"], r["period"]) for r in R if r["report"] != Q):
    g = lambda i: D[rep, per, i]["value"]
    print(rep, per, "gross profit diff", g("net_revenue") - g("cogs") - g("gross_profit"),
          "| resources diff", g("total_liabilities") + g("equity") - g("total_resources"),
          "| assets diff", g("total_assets") - g("total_resources"))
print("FY2024 differences between reports:",
      [i for i in FY25 if D["DHG_FY2025", "FY2024", i]["value"] != D["DHG_FY2024", "FY2024", i]["value"]])
for r in R:
    f = lambda v: f"{v:,}".replace(",", ".")
    print(r["report"], r["period"], "p%02d" % r["page"], r["code"], r["item"], f(r["value"]),
          [f(c["value"]) for c in r["components"]])
