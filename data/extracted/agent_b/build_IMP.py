"""Agent B: IMP figures read from data/pages/IMP_*/pNN.png. Builds IMP.json next to this script."""
import json
from pathlib import Path
OUT = Path(__file__).with_name("IMP.json")
n = lambda s: int(s.replace(".", ""))
R = []
NC = "Printed as an unsigned cost line."
SINGLE = "IMP has associates but no subsidiaries, so its single set of statements is used."
RECLASS = (" As audited. The Q3 2026 report (p05 opening column, note IX on p37) later reclassifies the 31/12/2025 "
           "balances under Circular 99: 110 = 189.537.666.772 and 123 = 214.203.935.191, moved from other receivables.")
NOASSOC = "no such line in the income statement"
NOPARENT = ("No separate line 61 for parent shareholders; profit after tax (60) used because the report "
            "shows no minority interest.")

def add(rep, per, item, page, label, code, v, note="", comps=None):
    c = [{"label": a, "code": b, "page": page, "value": n(x)} for a, b, x in (comps or [])]
    R.append(dict(company="IMP", period=per, item=item, value=sum(k["value"] for k in c) if c else n(v),
                  report=rep, page=page, label=label, code=code, unit="VND", components=c, note=note))

def annual(rep, pers, pg, ltd_notes, d):
    """pg: page numbers for assets (current), assets (total), resources, income statement, cash flow."""
    a1, a2, l, i, c = pg
    for k, p in enumerate(pers):
        g = lambda key: d[key][k]
        a = lambda *x, **kw: add(rep, p, *x, **kw)
        a("net_revenue", i, "Doanh thu thuần về bán hàng (10 = 01 - 02)", "10", g("rev"), SINGLE)
        a("cogs", i, "Giá vốn hàng bán", "11", g("cogs"), NC)
        a("selling_admin_expense", i, "Chi phí bán hàng + Chi phí quản lý doanh nghiệp", "25+26", None,
          "Sum of two lines. " + NC,
          comps=[("Chi phí bán hàng", "25", g("sell")), ("Chi phí quản lý doanh nghiệp", "26", g("adm"))])
        a("profit_before_tax", i, "Lợi nhuận kế toán trước thuế (50 = 30 + 40)", "50", g("pbt"))
        a("net_profit_parent", i, "Lợi nhuận thuần sau thuế TNDN (60 = 50 - 51 - 52)", "60", g("npt"), NOPARENT)
        a("cash_and_deposits", a1, "Tiền và các khoản tương đương tiền + Đầu tư nắm giữ đến ngày đáo hạn", "110+123",
          None, "Sum of two lines." + (RECLASS if p == "FY2025" else ""),
          comps=[("Tiền và các khoản tương đương tiền", "110", g("cash")),
                 ("Đầu tư nắm giữ đến ngày đáo hạn", "123", g("htm"))])
        a("trade_receivables", a1, "Phải thu của khách hàng", "131", g("rec"), "Before provision (137).")
        a("inventory", a1, "Hàng tồn kho", "140", g("inv"), "Net of provision (149).")
        a("total_assets", a2, "TỔNG TÀI SẢN (270 = 100 + 200)", "270", g("ta"))
        a("trade_payables", l, "Phải trả người bán", "311", g("pay"))
        a("total_debt", l, "Vay ngắn hạn + Vay dài hạn", "320+338", None,
          "Sum of two lines. Labels mention borrowings only, no finance leases. " + ltd_notes[k],
          comps=[("Vay ngắn hạn", "320", g("std")), ("Vay dài hạn", "338", g("ltd"))])
        a("equity", l, "VỐN CHỦ SỞ HỮU (400 = 410)", "400", g("eq"), "No minority interest line (429) is shown.")
        a("depreciation_amortization", c, "Khấu hao và phân bổ", "02", g("da"))
        a("operating_cash_flow", c, "Lưu chuyển tiền thuần từ các hoạt động kinh doanh", "20", g("ocf"),
          "Printed in parentheses (net outflow)." if g("ocf").startswith("-") else "")
        a("capex", c, "Tiền chi mua sắm tài sản cố định", "21", g("capex"),
          "Printed in parentheses (outflow); stored as positive.")
        a("gross_profit", i, "Lợi nhuận gộp (20 = 10 - 11)", "20", g("gp"))
        a("share_of_associates", i, "", "", "0", NOASSOC)
        a("net_profit_total", i, "Lợi nhuận thuần sau thuế TNDN (60 = 50 - 51 - 52)", "60", g("npt"))
        a("total_liabilities", l, "NỢ PHẢI TRẢ (300 = 310 + 330)" if rep == "IMP_FY2025" else "NỢ PHẢI TRẢ (300 = 310)",
          "300", g("tl"))
        a("total_resources", l, "TỔNG NGUỒN VỐN (440 = 300 + 400)", "440", g("tr"))

annual("IMP_FY2025", ["FY2025", "FY2024"], (10, 11, 12, 13, 14),
       ["", "Line 338 is printed as '-' in the 1/1/2025 column, counted as 0."], dict(
    rev=("2.441.085.482.086", "2.205.119.938.413"), cogs=("1.439.521.365.889", "1.349.562.785.723"),
    sell=("378.319.050.089", "312.128.895.184"), adm=("160.809.618.517", "128.270.026.259"),
    pbt=("446.247.738.093", "404.192.934.555"), npt=("349.138.023.396", "320.862.393.082"),
    cash=("189.193.228.415", "161.983.318.837"), htm=("212.102.279.452", "142.000.000.000"),
    rec=("327.745.841.927", "338.511.953.567"), inv=("677.715.255.584", "705.082.185.428"),
    ta=("2.782.634.485.220", "2.504.776.666.933"), pay=("80.782.812.173", "77.043.981.904"),
    std=("112.779.232.151", "86.121.678.048"), ltd=("100.000.000.000", "0"),
    eq=("2.306.522.178.891", "2.183.119.168.600"), da=("104.717.914.773", "105.636.226.909"),
    ocf=("54.171.220.017", "216.267.565.018"), capex=("26.878.929.585", "96.770.733.614"),
    gp=("1.001.564.116.197", "855.557.152.690"), tl=("476.112.306.329", "321.657.498.333"),
    tr=("2.782.634.485.220", "2.504.776.666.933")))
NO338 = "No line 338 in this report (total liabilities = 310 only), counted as 0."
annual("IMP_FY2024", ["FY2024", "FY2023"], (9, 10, 11, 12, 13), [NO338, NO338], dict(
    rev=("2.205.119.938.413", "1.994.036.910.377"), cogs=("1.349.562.785.723", "1.183.501.179.178"),
    sell=("312.128.895.184", "309.885.867.749"), adm=("128.270.026.259", "119.602.910.146"),
    pbt=("404.192.934.555", "377.272.934.101"), npt=("320.862.393.082", "299.556.005.542"),
    cash=("161.983.318.837", "106.200.569.241"), htm=("142.000.000.000", "93.000.000.000"),
    rec=("338.511.953.567", "256.814.120.627"), inv=("705.082.185.428", "699.445.523.731"),
    ta=("2.504.776.666.933", "2.392.615.157.119"), pay=("77.043.981.904", "70.504.681.886"),
    std=("86.121.678.048", "49.421.829.063"), ltd=("0", "0"),
    eq=("2.183.119.168.600", "2.084.578.943.585"), da=("105.636.226.909", "82.642.281.566"),
    ocf=("216.267.565.018", "-39.534.839.624"), capex=("96.770.733.614", "63.529.641.231"),
    gp=("855.557.152.690", "810.535.731.199"), tl=("321.657.498.333", "308.036.213.534"),
    tr=("2.504.776.666.933", "2.392.615.157.119")))

for p, col, rev, np in (("9M2026", "Lũy kế từ đầu năm - Năm nay", "1.652.090.382.216", "259.910.736.331"),
                        ("9M2025", "Lũy kế từ đầu năm - Năm trước", "1.800.306.470.770", "241.648.454.978")):
    q = lambda *x: add("IMP_Q3_2026", p, *x)
    c = f"Column '{col}'. "
    q("net_revenue", 9, "Doanh thu thuần về bán hàng và cung cấp dịch vụ (10 = 01 - 02)", "10", rev, c + SINGLE)
    q("net_profit_parent", 9, "Lợi nhuận sau thuế TNDN (60 = 50 - 51 - 52)", "60", np, c + NOPARENT)
    q("share_of_associates", 9, "", "", "0", c + NOASSOC)
    q("net_profit_total", 9, "Lợi nhuận sau thuế TNDN (60 = 50 - 51 - 52)", "60", np, c.strip())

OUT.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

# Flags only, never used to fill or change a figure. Other printed lines: 21, 22, 40, 51.
R = json.loads(OUT.read_text(encoding="utf-8"))
print(len(R), "rows; nulls", sum(r["value"] is None for r in R))
fin = {"FY2025": (22686264409, 40118880811, 1244906904, 97109714697),
       "FY2024": (13318220218, 25191684060, 908167150, 83330541473),
       "FY2023": (24848784739, 31489183352, 2866379410, 77716928559)}
for rep in ("IMP_FY2025", "IMP_FY2024"):
    for p in sorted({r["period"] for r in R if r["report"] == rep}):
        v = {r["item"]: r["value"] for r in R if r["report"] == rep and r["period"] == p}
        f = fin[p]
        print(rep, p, v["net_revenue"] - v["cogs"] == v["gross_profit"],
              v["total_assets"] == v["total_resources"] == v["total_liabilities"] + v["equity"],
              v["gross_profit"] + f[0] - f[1] - v["selling_admin_expense"] + f[2] == v["profit_before_tax"],
              v["profit_before_tax"] - f[3] == v["net_profit_total"])
a, b = [{r["item"]: r["value"] for r in R if r["report"] == x and r["period"] == "FY2024"}
        for x in ("IMP_FY2025", "IMP_FY2024")]
print("FY2024 same in both:", a == b)
