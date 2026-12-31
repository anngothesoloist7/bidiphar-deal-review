"""Agent B: figures read by eye from the TRA page images. Builds TRA.json next to this script."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("TRA.json")
R = []
NC = "Printed in parentheses (cost/outflow); stored as positive."
NO_ASSOC = "no such line in the income statement"


def n(s):
    return int(s.replace(".", ""))


def add(rep, per, item, page, label, code, v, note="", comps=None):
    c = [{"label": a, "code": b, "page": page, "value": n(x)} for a, b, x in (comps or [])]
    R.append(dict(company="TRA", period=per, item=item, value=sum(k["value"] for k in c) if c else n(v),
                  report=rep, page=page, label=label, code=code, unit="VND", components=c, note=note))


def annual(rep, pers, pg, debt, d):
    """pg: PDF pages; debt: (short label, long label, note per column)."""
    for i, p in enumerate(pers):
        g = lambda k: d[k][i]
        a = lambda *x, **k: add(rep, p, *x, **k)
        a("net_revenue", pg["is"], "Doanh thu thuần về bán hàng và cung cấp dịch vụ", "10", g("rev"))
        a("cogs", pg["is"], "Giá vốn hàng bán và dịch vụ cung cấp", "11", g("cogs"), NC)
        a("selling_admin_expense", pg["is"], "Chi phí bán hàng + Chi phí quản lý doanh nghiệp", "25+26", None,
          "Sum of two lines. " + NC,
          comps=[("Chi phí bán hàng", "25", g("sell")), ("Chi phí quản lý doanh nghiệp", "26", g("adm"))])
        a("profit_before_tax", pg["is"], "Tổng lợi nhuận kế toán trước thuế", "50", g("pbt"))
        a("net_profit_parent", pg["is2"], "Lợi nhuận sau thuế của công ty mẹ", "61", g("npp"),
          "Own line, on the continuation page of the income statement."
          + (" Column headed 'Năm trước (Trình bày lại)' on this page only; recorded as printed." if i else ""))
        a("cash_and_deposits", pg["bs1"], "Tiền và các khoản tương đương tiền + Đầu tư nắm giữ đến ngày đáo hạn",
          "110+123", None, "Sum of two lines. Excludes trading securities (121) of 10.000.000.000.",
          comps=[("Tiền và các khoản tương đương tiền", "110", g("cash")),
                 ("Đầu tư nắm giữ đến ngày đáo hạn", "123", g("htm"))])
        a("trade_receivables", pg["bs1"], "Phải thu ngắn hạn của khách hàng", "131", g("rec"), "Before provision (137).")
        a("inventory", pg["bs1"], "Hàng tồn kho", "140", g("inv"), "Net of provision (149).")
        a("total_assets", pg["ta"], "TỔNG CỘNG TÀI SẢN", "270", g("ta"))
        a("trade_payables", pg["bs2"], "Phải trả người bán ngắn hạn", "311", g("pay"))
        a("total_debt", pg["bs2"], f"{debt[0]} + {debt[1]}", "320+338", None, debt[2][i],
          comps=[(debt[0], "320", g("std")), (debt[1], "338", g("ltd"))])
        a("equity", pg["bs2"], "VỐN CHỦ SỞ HỮU", "400", g("eq"),
          "Line 400; includes minority interest (429) and 430 'Nguồn kinh phí và quỹ khác'.")
        a("depreciation_amortization", pg["cf"], "Khấu hao tài sản cố định hữu hình, hao mòn tài sản cố định vô hình "
          "và phân bổ tiền thuê đất trả trước dài hạn", "02", g("da"),
          "Label also covers allocation of long-term prepaid land rent.")
        a("operating_cash_flow", pg["cf"], "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "20", g("ocf"))
        a("capex", pg["cf"], "Tiền chi để mua sắm, xây dựng tài sản cố định và tài sản dài hạn khác", "21", g("capex"), NC)
        a("gross_profit", pg["is"], "Lợi nhuận gộp về bán hàng và cung cấp dịch vụ", "20", g("gp"))
        a("share_of_associates", pg["is"], "", "", "0", NO_ASSOC)
        a("net_profit_total", pg["is"], "Lợi nhuận sau thuế TNDN", "60", g("npt"))
        a("total_liabilities", pg["bs2"], "NỢ PHẢI TRẢ", "300", g("tl"))
        a("total_resources", pg["bs2"], "TỔNG CỘNG NGUỒN VỐN", "440", g("tr"))
        a("minority_interest", pg["bs2"], "Lợi ích của cổ đông không kiểm soát", "429", g("mi"))


annual("TRA_FY2025", ["FY2025", "FY2024"], {"bs1": 8, "ta": 9, "bs2": 10, "is": 11, "is2": 12, "cf": 13},
       ("Vay và nợ thuê tài chính ngắn hạn", "Vay và nợ thuê tài chính dài hạn",
        ["Sum of two lines.", "Sum of two lines. Line 338 is printed as '-' in this column; counted as 0."]), dict(
    rev=("2.657.210.307.728", "2.347.221.139.848"), cogs=("1.233.264.072.522", "1.110.765.054.153"),
    sell=("757.964.416.973", "625.016.144.416"), adm=("342.062.027.420", "304.984.668.591"),
    pbt=("347.552.240.575", "324.640.661.378"), npp=("249.654.508.066", "239.017.360.612"),
    cash=("175.952.242.209", "208.296.451.889"), htm=("519.511.868.671", "511.786.552.780"),
    rec=("354.270.646.864", "245.951.691.748"), inv=("562.573.892.788", "549.326.080.748"),
    ta=("2.322.602.816.583", "2.168.910.960.793"), pay=("257.463.443.500", "180.756.889.251"),
    std=("133.227.659.634", "189.908.590.601"), ltd=("2.931.967.594", "0"),
    eq=("1.686.286.252.079", "1.532.699.671.834"), da=("93.615.191.033", "91.408.482.495"),
    ocf=("282.965.221.133", "159.717.328.931"), capex=("109.486.910.858", "86.671.273.833"),
    gp=("1.423.946.235.206", "1.236.456.085.695"), npt=("278.366.102.167", "257.358.010.178"),
    tl=("636.316.564.504", "636.211.288.959"), tr=("2.322.602.816.583", "2.168.910.960.793"),
    mi=("133.474.749.304", "113.322.181.092")))

ABS = "Line 338 does not appear in this balance sheet (no 330 section); counted as 0. Label of 320 mentions borrowings only."
annual("TRA_FY2024", ["FY2024", "FY2023"], {"bs1": 8, "ta": 8, "bs2": 9, "is": 10, "is2": 11, "cf": 12},
       ("Vay ngắn hạn", "(no line 338)", [ABS, ABS]), dict(
    rev=("2.347.221.139.848", "2.299.235.459.009"), cogs=("1.110.765.054.153", "1.054.301.295.262"),
    sell=("625.016.144.416", "614.373.637.230"), adm=("304.984.668.591", "297.187.671.306"),
    pbt=("324.640.661.378", "360.667.618.755"), npp=("239.017.360.612", "263.248.297.789"),
    cash=("208.296.451.889", "367.084.837.901"), htm=("511.786.552.780", "405.028.664.105"),
    rec=("245.951.691.748", "216.114.816.916"), inv=("549.326.080.748", "467.898.029.137"),
    ta=("2.168.910.960.793", "2.123.900.644.209"), pay=("180.756.889.251", "144.122.184.789"),
    std=("189.908.590.601", "167.967.756.063"), ltd=("0", "0"),
    eq=("1.532.699.671.834", "1.489.054.787.015"), da=("91.408.482.495", "94.498.870.704"),
    ocf=("159.717.328.931", "287.974.736.696"), capex=("86.671.273.833", "100.529.642.315"),
    gp=("1.236.456.085.695", "1.244.934.163.747"), npt=("257.358.010.178", "285.268.918.604"),
    tl=("636.211.288.959", "634.845.857.194"), tr=("2.168.910.960.793", "2.123.900.644.209"),
    mi=("113.322.181.092", "109.730.385.704")))

for p, col, rev, npp, npt in (("9M2026", "Năm nay", "2.067.547.373.159", "178.692.353.482", "197.068.166.458"),
                              ("9M2025", "Năm trước", "1.935.840.361.668", "178.901.434.942", "200.807.355.111")):
    q = lambda *x: add("TRA_Q3_2026", p, *x)
    c = f"Column 'Luỹ kế từ đầu năm đến cuối kỳ này - {col}'."
    q("net_revenue", 1, "Doanh thu thuần về bán hàng và cung cấp dịch vụ", "10", rev, c)
    q("net_profit_parent", 1, "Lợi nhuận sau thuế của công ty mẹ", "61", npp, c)
    q("share_of_associates", 1, "", "", "0", NO_ASSOC)
    q("net_profit_total", 1, "Lợi nhuận sau thuế thu nhập doanh nghiệp", "60", npt, c)

OUT.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
R = json.loads(OUT.read_text(encoding="utf-8"))
print(len(R), "rows; nulls", sum(r["value"] is None for r in R))
assert len(R) == 92 and len({(r["report"], r["period"], r["item"]) for r in R}) == 92

# Checks against other printed lines (flags only; no figure is derived from them).
# Per year: financial income 21, financial expense 22, other profit 40, minority profit 62.
OTH = {"FY2025": (26344967479, 9210895554, 6498377837, 28711594101),
       "FY2024": (22973179666, 5544681226, 756890250, 18340649566),
       "FY2023": (30944555428, 4861545121, 1211753237, 22020620815)}
MIN9 = {"9M2026": 18375812976, "9M2025": 21905920169}


def vals(rep, p):
    return {r["item"]: r["value"] for r in R if r["report"] == rep and r["period"] == p}


for rep, ps in (("TRA_FY2025", ("FY2025", "FY2024")), ("TRA_FY2024", ("FY2024", "FY2023"))):
    for p in ps:
        v, f = vals(rep, p), OTH[p]
        print(rep, p, "gross", v["net_revenue"] - v["cogs"] == v["gross_profit"],
              "balance", v["total_assets"] == v["total_resources"] == v["total_liabilities"] + v["equity"],
              "pbt", v["gross_profit"] + f[0] - f[1] - v["selling_admin_expense"] + f[2] == v["profit_before_tax"],
              "parent+minority", v["net_profit_parent"] + f[3] == v["net_profit_total"])
for p, m in MIN9.items():
    v = vals("TRA_Q3_2026", p)
    print(p, "parent+minority", v["net_profit_parent"] + m == v["net_profit_total"])
print("FY2024 same in both reports:", vals("TRA_FY2025", "FY2024") == vals("TRA_FY2024", "FY2024"))
for r in R:
    print(r["report"], r["period"], "p%02d" % r["page"], r["item"], f'{r["value"]:,}'.replace(",", "."),
          [f'{c["value"]:,}'.replace(",", ".") for c in r["components"]] or "")
