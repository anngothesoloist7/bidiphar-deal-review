"""Agent B: build DHG.json from figures read by eye from data/pages/DHG_*/pNN.png.
Figures are typed exactly as printed (sign removed for costs and capex)."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("DHG.json")
n = lambda s: int(s.replace(".", ""))
R = []
SINGLE = "Single set of statements (titled 'Báo cáo tài chính', not consolidated); DHG has no subsidiaries, so this is the right set."
PAREN = "Printed in parentheses (cost/outflow); stored as positive."
NOLINE = "no such line in the income statement"
NPP = ("No separate line for profit attributable to parent shareholders and no minority interest in the report; "
       "profit after tax (60) used.")


def add(rep, per, item, page, label, code, v, note="", comps=None):
    c = [{"label": l, "code": k, "page": page, "value": n(x)} for l, k, x in (comps or [])]
    R.append({"company": "DHG", "period": per, "item": item,
              "value": sum(k["value"] for k in c) if c else n(v),
              "report": rep, "page": page, "label": label, "code": code, "unit": "VND",
              "components": c, "note": note})


def annual(rep, periods, pg, L, d, is_paren, extra):
    for i, per in enumerate(periods):
        g = lambda k: d[k][i]
        x = lambda item: extra.get((per, item), "")
        a = lambda *args, **k: add(rep, per, *args, **k)
        cost = PAREN if is_paren else ""
        a("net_revenue", pg["is"], L["rev"], "10", g("rev"), SINGLE)
        a("cogs", pg["is"], "Giá vốn hàng bán", "11", g("cogs"), cost)
        a("selling_admin_expense", pg["is"], "Chi phí bán hàng + Chi phí quản lý doanh nghiệp", "25+26", None,
          ("Sum of two lines. " + cost).strip(),
          comps=[("Chi phí bán hàng", "25", g("sell")), ("Chi phí quản lý doanh nghiệp", "26", g("adm"))])
        a("profit_before_tax", pg["is"], "Tổng lợi nhuận kế toán trước thuế", "50", g("pbt"))
        a("net_profit_parent", pg["is"], L["np"], "60", g("np"), NPP)
        a("cash_and_deposits", pg["as"], L["cash"] + " + Đầu tư nắm giữ đến ngày đáo hạn", "110+123", None,
          "Sum of two lines.",
          comps=[(L["cash"], "110", g("cash")), ("Đầu tư nắm giữ đến ngày đáo hạn", "123", g("htm"))])
        a("trade_receivables", pg["as"], "Phải thu ngắn hạn của khách hàng", "131", g("rec"), "Before provision (137).")
        a("inventory", pg["as"], "Hàng tồn kho", "140", g("inv"), "Net of provision (149).")
        a("total_assets", pg["ta"], "TỔNG CỘNG TÀI SẢN", "270", g("ta"))
        a("trade_payables", pg["li"], "Phải trả người bán ngắn hạn", "311", g("pay"))
        a("total_debt", pg["li"], "Vay ngắn hạn", "320+338", None,
          ("No long-term borrowings line (338) in the balance sheet; counted as 0. " + x("total_debt")).strip(),
          comps=[("Vay ngắn hạn", "320", g("std")), ("(line 338 absent)", "338", "0")])
        a("equity", pg["li"], "VỐN CHỦ SỞ HỮU", "400", g("eq"), "No minority interest line (429).")
        a("depreciation_amortization", pg["cf"], L["da"], "02", g("da"))
        a("operating_cash_flow", pg["cf"], "Lưu chuyển tiền thuần từ hoạt động kinh doanh", "20", g("ocf"))
        a("capex", pg["cf"], L["capex"], "21", g("capex"), PAREN)
        a("gross_profit", pg["is"], L["gp"], "20", g("gp"))
        a("share_of_associates", pg["is"], "", "24", "0", NOLINE)
        a("net_profit_total", pg["is"], L["np"], "60", g("np"))
        a("total_liabilities", pg["li"], "NỢ PHẢI TRẢ", "300", g("tl"))
        a("total_resources", pg["li"], "TỔNG CỘNG NGUỒN VỐN", "440", g("tr"))


annual("DHG_FY2025", ["FY2025", "FY2024"], {"as": 7, "ta": 8, "li": 9, "is": 10, "cf": 11},
       {"rev": "Doanh thu thuần về bán hàng và cung cấp dịch vụ",
        "gp": "Lợi nhuận gộp về bán hàng và cung cấp dịch vụ",
        "np": "Lợi nhuận sau thuế thu nhập doanh nghiệp",
        "cash": "Tiền và các khoản tương đương tiền",
        "da": "Khấu hao tài sản cố định và bất động sản đầu tư",
        "capex": "Tiền chi mua sắm, xây dựng tài sản cố định và các tài sản dài hạn khác"},
       {"rev": ("5.266.962.684.050", "4.884.867.655.092"),
        "cogs": ("2.760.593.928.931", "2.747.101.521.942"),
        "gp": ("2.506.368.755.119", "2.137.766.133.150"),
        "sell": ("1.157.316.021.444", "904.667.099.165"),
        "adm": ("396.384.204.006", "312.823.418.686"),
        "pbt": ("986.599.267.177", "904.484.566.816"),
        "np": ("852.354.107.582", "778.920.119.960"),
        "cash": ("129.895.664.996", "62.857.547.612"),
        "htm": ("2.024.000.000.000", "2.745.000.000.000"),
        "rec": ("615.182.622.035", "556.907.648.937"),
        "inv": ("1.024.618.562.192", "1.115.429.265.990"),
        "ta": ("5.173.881.628.997", "5.959.243.276.265"),
        "pay": ("391.630.655.164", "167.297.346.734"),
        "std": ("0", "649.913.916.414"),
        "eq": ("4.137.265.175.952", "4.094.755.097.969"),
        "da": ("119.007.964.694", "169.695.469.422"),
        "ocf": ("1.212.967.705.385", "1.317.583.405.328"),
        "capex": ("31.136.402.852", "88.704.714.502"),
        "tl": ("1.036.616.453.045", "1.864.488.178.296"),
        "tr": ("5.173.881.628.997", "5.959.243.276.265")},
       False, {("FY2025", "total_debt"): "Short-term borrowings (320) shown as '-', counted as 0."})

annual("DHG_FY2024", ["FY2024", "FY2023"], {"as": 9, "ta": 9, "li": 10, "is": 11, "cf": 12},
       {"rev": "Doanh thu thuần về bán hàng",
        "gp": "Lợi nhuận gộp về bán hàng",
        "np": "Lợi nhuận thuần sau thuế thu nhập doanh nghiệp",
        "cash": "Tiền",
        "da": "Khấu hao và hao mòn tài sản cố định (“TSCĐ”) và bất động sản đầu tư",
        "capex": "Tiền chi để mua sắm, xây dựng TSCĐ và tài sản dài hạn khác"},
       {"rev": ("4.884.867.655.092", "5.015.395.040.721"),
        "cogs": ("2.747.101.521.942", "2.671.849.997.386"),
        "gp": ("2.137.766.133.150", "2.343.545.043.335"),
        "sell": ("904.667.099.165", "978.424.470.755"),
        "adm": ("312.823.418.686", "312.839.173.012"),
        "pbt": ("904.484.566.816", "1.159.174.385.084"),
        "np": ("778.920.119.960", "1.050.662.658.695"),
        "cash": ("62.857.547.612", "94.134.026.358"),
        "htm": ("2.745.000.000.000", "2.230.000.000.000"),
        "rec": ("556.907.648.937", "564.316.568.263"),
        "inv": ("1.115.429.265.990", "1.534.636.314.655"),
        "ta": ("5.959.243.276.265", "6.110.474.220.572"),
        "pay": ("167.297.346.734", "217.976.497.330"),
        "std": ("649.913.916.414", "572.164.547.560"),
        "eq": ("4.094.755.097.969", "4.852.934.674.270"),
        "da": ("169.695.469.422", "88.703.980.639"),
        "ocf": ("1.317.583.405.328", "240.171.214.767"),
        "capex": ("88.704.714.502", "486.342.533.930"),
        "tl": ("1.864.488.178.296", "1.257.539.546.302"),
        "tr": ("5.959.243.276.265", "6.110.474.220.572")},
       True, {})

NP = "Lợi nhuận sau thuế thu nhập doanh nghiệp"
C99 = "Nine-month column. Report follows Circular 99."
for per, rev, np in (("9M2026", "3.584.485.515.609", "712.841.044.401"),
                     ("9M2025", "3.524.490.878.538", "712.778.990.012")):
    q = lambda *a: add("DHG_Q3_2026", per, *a)
    q("net_revenue", 6, "Doanh thu thuần về bán hàng và cung cấp dịch vụ", "10", rev, C99 + " " + SINGLE)
    q("net_profit_parent", 6, NP, "60", np, C99 + " " + NPP)
    q("share_of_associates", 6, "", "", "0",
      NOLINE + ". Code 24 in this report is interest expense ('Trong đó: Chi phí lãi vay'), not associates.")
    q("net_profit_total", 6, NP, "60", np, C99)

OUT.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
rows = json.loads(OUT.read_text(encoding="utf-8"))
assert len(rows) == 88, len(rows)
print(len(rows), "rows written to", OUT.name)
