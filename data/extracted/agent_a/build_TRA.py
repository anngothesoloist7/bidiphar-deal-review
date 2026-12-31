"""Agent A: Traphaco (TRA) figures read from page images; writes TRA.json next to this file."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("TRA.json")
rows = []


def n(s):
    return int(s.replace(".", ""))


def add(p, item, v, rep, pg, label, code, comp=(), note=""):
    rows.append(dict(company="TRA", period=p, item=item, value=v, report=rep, page=pg, label=label,
                     code=code, unit="VND", components=list(comp), note=note))


CST = "Printed in brackets (outflow/expense); stored as a positive number."
NOASSOC = "no such line in the income statement"
RESTATED = {
    ("TRA_FY2025", "FY2024"): "Column headed 'Năm trước (Trình bày lại)' on this page. The value equals the "
                              "FY2024 report's own current-year figure; basic EPS differs (4.982 here, 4.990 there).",
    ("TRA_FY2024", "FY2023"): "Column headed 'Năm trước (Trình bày lại)' on this page; recorded as printed.",
}
NR = "Doanh thu thuần về bán hàng và cung cấp dịch vụ"

# item, page in FY2025 report, page in FY2024 report, label (list = summed lines), code, note
S = [
    ("net_revenue", 11, 10, NR, "10", ""),
    ("cogs", 11, 10, "Giá vốn hàng bán và dịch vụ cung cấp", "11", CST),
    ("selling_admin_expense", 11, 10, [("Chi phí bán hàng", "25"), ("Chi phí quản lý doanh nghiệp", "26")], "25+26", CST),
    ("profit_before_tax", 11, 10, "Tổng lợi nhuận kế toán trước thuế", "50", ""),
    ("net_profit_parent", 12, 11, "Lợi nhuận sau thuế của công ty mẹ", "61", ""),
    ("cash_and_deposits", 8, 8, [("Tiền và các khoản tương đương tiền", "110"), ("Đầu tư nắm giữ đến ngày đáo hạn", "123")],
     "110+123", "Trading securities (121) of 10.000.000.000 are excluded, per the item definition."),
    ("trade_receivables", 8, 8, "Phải thu ngắn hạn của khách hàng", "131", "Before provision; provision is a separate line (137)."),
    ("inventory", 8, 8, "Hàng tồn kho", "140", "Net of provision (149)."),
    ("total_assets", 9, 8, "TỔNG CỘNG TÀI SẢN", "270", ""),
    ("trade_payables", 10, 9, "Phải trả người bán ngắn hạn", "311", ""),
    ("total_debt", 10, 9, None, "320+338", ""),
    ("equity", 10, 9, "VỐN CHỦ SỞ HỮU", "400", "Includes minority interest (429) and other funds (430)."),
    ("depreciation_amortization", 13, 12, "Khấu hao tài sản cố định hữu hình, hao mòn tài sản cố định vô hình và phân bổ "
     "tiền thuê đất trả trước dài hạn", "02", "Line also includes amortisation of long-term prepaid land rental."),
    ("operating_cash_flow", 13, 12, "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "20", ""),
    ("capex", 13, 12, "Tiền chi để mua sắm, xây dựng tài sản cố định và tài sản dài hạn khác", "21", CST),
    ("gross_profit", 11, 10, "Lợi nhuận gộp về bán hàng và cung cấp dịch vụ", "20", ""),
    ("share_of_associates", 11, 10, "", "", NOASSOC),
    ("net_profit_total", 11, 10, "Lợi nhuận sau thuế TNDN", "60", ""),
    ("total_liabilities", 10, 9, "NỢ PHẢI TRẢ", "300", ""),
    ("total_resources", 10, 9, "TỔNG CỘNG NGUỒN VỐN", "440", ""),
    ("minority_interest", 10, 9, "Lợi ích của cổ đông không kiểm soát", "429", ""),
]
DEBT = {
    "TRA_FY2025": [("Vay và nợ thuê tài chính ngắn hạn", "320"), ("Vay và nợ thuê tài chính dài hạn", "338")],
    "TRA_FY2024": [("Vay ngắn hạn", "320"), ("", "338")],
}
DEBTNOTE = {
    ("TRA_FY2025", "FY2025"): "",
    ("TRA_FY2025", "FY2024"): "Long-term borrowings (338) shown as '-'; counted as 0.",
    ("TRA_FY2024", "FY2024"): "No long-term borrowings line (338) in this report; counted as 0.",
    ("TRA_FY2024", "FY2023"): "No long-term borrowings line (338) in this report; counted as 0.",
}
# Digits as printed, same order as S; two numbers = two components
V = {
    ("TRA_FY2025", "FY2025"): """2.657.210.307.728
1.233.264.072.522
757.964.416.973 342.062.027.420
347.552.240.575
249.654.508.066
175.952.242.209 519.511.868.671
354.270.646.864
562.573.892.788
2.322.602.816.583
257.463.443.500
133.227.659.634 2.931.967.594
1.686.286.252.079
93.615.191.033
282.965.221.133
109.486.910.858
1.423.946.235.206
0
278.366.102.167
636.316.564.504
2.322.602.816.583
133.474.749.304""",
    ("TRA_FY2025", "FY2024"): """2.347.221.139.848
1.110.765.054.153
625.016.144.416 304.984.668.591
324.640.661.378
239.017.360.612
208.296.451.889 511.786.552.780
245.951.691.748
549.326.080.748
2.168.910.960.793
180.756.889.251
189.908.590.601 0
1.532.699.671.834
91.408.482.495
159.717.328.931
86.671.273.833
1.236.456.085.695
0
257.358.010.178
636.211.288.959
2.168.910.960.793
113.322.181.092""",
    ("TRA_FY2024", "FY2024"): """2.347.221.139.848
1.110.765.054.153
625.016.144.416 304.984.668.591
324.640.661.378
239.017.360.612
208.296.451.889 511.786.552.780
245.951.691.748
549.326.080.748
2.168.910.960.793
180.756.889.251
189.908.590.601 0
1.532.699.671.834
91.408.482.495
159.717.328.931
86.671.273.833
1.236.456.085.695
0
257.358.010.178
636.211.288.959
2.168.910.960.793
113.322.181.092""",
    ("TRA_FY2024", "FY2023"): """2.299.235.459.009
1.054.301.295.262
614.373.637.230 297.187.671.306
360.667.618.755
263.248.297.789
367.084.837.901 405.028.664.105
216.114.816.916
467.898.029.137
2.123.900.644.209
144.122.184.789
167.967.756.063 0
1.489.054.787.015
94.498.870.704
287.974.736.696
100.529.642.315
1.244.934.163.747
0
285.268.918.604
634.845.857.194
2.123.900.644.209
109.730.385.704""",
}
# Used only for the arithmetic check below: profit after tax of minority shareholders (62)
MINORITY_PROFIT = {
    ("TRA_FY2025", "FY2025"): "28.711.594.101", ("TRA_FY2025", "FY2024"): "18.340.649.566",
    ("TRA_FY2024", "FY2024"): "18.340.649.566", ("TRA_FY2024", "FY2023"): "22.020.620.815",
}

for (rep, per), text in V.items():
    lines = text.split("\n")
    assert len(lines) == len(S)
    for (item, pg25, pg24, label, code, note), line in zip(S, lines):
        pg = pg25 if rep == "TRA_FY2025" else pg24
        vals = [n(x) for x in line.split()]
        if item == "total_debt":
            label, note = DEBT[rep], DEBTNOTE[rep, per]
        if item == "net_profit_parent":
            note = RESTATED.get((rep, per), "")
        if isinstance(label, list):
            assert len(vals) == len(label)
            comp = [dict(label=a, code=b, page=pg, value=v) for (a, b), v in zip(label, vals)]
            add(per, item, sum(vals), rep, pg, " + ".join(a for a, _ in label if a), code, comp, note)
        else:
            assert len(vals) == 1
            add(per, item, vals[0], rep, pg, label, code, (), note)

Q = "TRA_Q3_2026"
for per, col, rev, parent, total in (
    ("9M2026", "Năm nay", "2.067.547.373.159", "178.692.353.482", "197.068.166.458"),
    ("9M2025", "Năm trước", "1.935.840.361.668", "178.901.434.942", "200.807.355.111"),
):
    c = f"Column 'Luỹ kế từ đầu năm đến cuối kỳ này - {col}'."
    add(per, "net_revenue", n(rev), Q, 1, NR, "10", (), c)
    add(per, "net_profit_parent", n(parent), Q, 1, "Lợi nhuận sau thuế của công ty mẹ", "61", (), c)
    add(per, "share_of_associates", 0, Q, 1, "", "", (), NOASSOC)
    add(per, "net_profit_total", n(total), Q, 1, "Lợi nhuận sau thuế thu nhập doanh nghiệp", "60", (), c)

OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

R = json.loads(OUT.read_text(encoding="utf-8"))
assert len(R) == 92 and len({(r["report"], r["period"], r["item"]) for r in R}) == 92
print("rows", len(R), "null", sum(r["value"] is None for r in R))
D = {(r["report"], r["period"], r["item"]): r["value"] for r in R}
for k in V:
    def g(i):
        return D[k + (i,)]
    print(k, "differences (expect 0):", g("net_revenue") - g("cogs") - g("gross_profit"),
          g("total_liabilities") + g("equity") - g("total_resources"), g("total_assets") - g("total_resources"),
          g("net_profit_parent") + n(MINORITY_PROFIT[k]) - g("net_profit_total"))
for r in R:
    print(r["report"], r["period"], "p%02d" % r["page"], r["code"], r["item"], f'{r["value"]:,}'.replace(",", "."),
          [f'{c["value"]:,}'.replace(",", ".") for c in r["components"]])
