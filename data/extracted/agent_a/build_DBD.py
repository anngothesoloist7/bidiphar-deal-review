import json
from pathlib import Path
OUT=Path(__file__).with_name("DBD.json")
rows=[]
n=lambda s:int(s.replace(".",""))
def add(p,item,v,rep,pg,l,c,comp=(),note=""):
    rows.append(dict(company="DBD",period=p,item=item,value=v,report=rep,page=pg,label=l,code=c,unit="VND",components=list(comp),note=note))
CST="Printed in brackets (outflow/expense); stored as a positive number."
NR="Doanh thu thuần về bán hàng và cung cấp dịch vụ"
S=[ # item, page, label, code, note ; list = components
("net_revenue",10,NR,"10",""),
("cogs",10,"Giá vốn hàng bán và dịch vụ cung cấp","11",CST),
("selling_admin_expense",10,[("Chi phí bán hàng","25"),("Chi phí quản lý doanh nghiệp","26")],"25+26",CST),
("profit_before_tax",10,"Tổng lợi nhuận kế toán trước thuế","50",""),
("net_profit_parent",11,"Lợi nhuận sau thuế của cổ đông công ty mẹ","61",""),
("cash_and_deposits",8,[("Tiền và các khoản tương đương tiền","110"),("Đầu tư nắm giữ đến ngày đáo hạn","123")],"110+123",""),
("trade_receivables",8,"Phải thu ngắn hạn của khách hàng","131","Before provision; provision is a separate line (137)."),
("inventory",8,"Hàng tồn kho","140","Net of provision (149)."),
("total_assets",8,"TỔNG CỘNG TÀI SẢN","270",""),
("trade_payables",9,"Phải trả người bán ngắn hạn","311",""),
("total_debt",9,[("Vay ngắn hạn","320"),("Vay dài hạn","338")],"320+338",""),
("equity",9,"VỐN CHỦ SỞ HỮU","400","Includes other funds (430); no minority interest line is shown."),
("depreciation_amortization",12,None,"02",""),
("operating_cash_flow",12,"Lưu chuyển tiền thuần từ hoạt động kinh doanh","20",""),
("capex",12,"Tiền chi để mua sắm, xây dựng tài sản cố định","21",CST),
("gross_profit",10,"Lợi nhuận gộp về bán hàng và cung cấp dịch vụ","20",""),
("share_of_associates",10,None,"24",""),
("net_profit_total",10,"Lợi nhuận thuần sau thuế TNDN","60",""),
("total_liabilities",9,"NỢ PHẢI TRẢ","300",""),
("total_resources",9,"TỔNG CỘNG NGUỒN VỐN","440",""),
]
LAB={"DBD_FY2025":{"depreciation_amortization":"Khấu hao và hao mòn tài sản cố định","share_of_associates":"Phần lãi từ công ty liên kết"},
"DBD_FY2024":{"depreciation_amortization":"Khấu hao và hao mòn","share_of_associates":"Phần lãi trong công ty liên kết"}}
V={
("DBD_FY2025","FY2025"):"""1.865.379.589.631
981.000.795.265
418.308.462.079 139.794.488.425
346.082.036.380
291.940.164.606
202.783.644.602 409.200.000.000
495.347.003.230
366.109.634.763
2.596.213.715.266
217.824.029.248
43.214.775.628 132.000.000.000
1.735.978.930.677
51.021.340.822
615.187.352.067
408.573.235.412
884.378.794.366
12.280.174.884
291.940.164.606
860.234.784.589
2.596.213.715.266""",
("DBD_FY2025","FY2024"):"""1.727.548.387.571
894.975.138.716
404.195.096.035 122.785.668.843
325.135.524.331
275.181.949.187
314.198.731.825 124.419.765.300
504.877.324.434
505.380.962.218
2.264.206.532.716
160.802.900.081
35.913.500.637 28.000.000.000
1.661.140.815.717
48.112.079.145
264.730.278.527
148.745.141.676
832.573.248.855
27.063.089.931
275.181.949.187
603.065.716.999
2.264.206.532.716""",
("DBD_FY2024","FY2024"):"""1.727.548.387.571
894.975.138.716
404.195.096.035 122.785.668.843
325.135.524.331
275.181.949.187
314.198.731.825 124.419.765.300
504.877.324.434
505.380.962.218
2.264.206.532.716
160.802.900.081
35.913.500.637 28.000.000.000
1.661.140.815.717
48.112.079.145
264.730.278.527
148.745.141.676
832.573.248.855
27.063.089.931
275.181.949.187
603.065.716.999
2.264.206.532.716""",
("DBD_FY2024","FY2023"):"""1.651.769.578.959
853.249.521.398
375.562.332.884 125.976.158.264
320.086.360.285
269.054.870.446
87.837.172.191 221.193.126.650
499.325.523.670
487.852.855.794
1.988.909.304.796
125.403.585.498
35.267.119.497 44.000.000.000
1.432.841.539.789
45.969.672.283
282.356.349.505
133.693.568.807
798.520.057.561
28.704.019.669
269.054.870.446
556.067.765.007
1.988.909.304.796"""}
for (rep,per),t in V.items():
    ls=t.split("\n"); assert len(ls)==len(S)
    for (it,pg,lab,code,note),x in zip(S,ls):
        vs=[n(a) for a in x.split()]
        if isinstance(lab,list):
            assert len(vs)==2
            comp=[dict(label=a,code=b,page=pg,value=v) for (a,b),v in zip(lab,vs)]
            add(per,it,sum(vs),rep,pg," + ".join(a for a,_ in lab),code,comp,note)
        else:
            assert len(vs)==1
            add(per,it,vs[0],rep,pg,lab or LAB[rep][it],code,(),note)
Q="DBD_Q3_2026"
for per,a,b,c in (("9M2026","1.379.839.391.980","28.663.657.967","253.910.251.894"),("9M2025","1.355.280.442.229","3.149.956.573","231.254.791.150")):
    col="Column 'Lũy kế 9T Năm %s'. "%per[2:]
    add(per,"net_revenue",n(a),Q,6,NR+" (10=01-02)","10",(),col.strip())
    add(per,"net_profit_parent",n(c),Q,6,"Lợi nhuận sau thuế (60=50-51-52)","60",(),col+"No separate line for profit attributable to the parent (61). Profit after tax (60) used: the report shows no minority interest in the income statement or in equity (page 5).")
    add(per,"share_of_associates",n(b),Q,6,"Phần lãi trong công ty liên kết, liên doanh","27",(),col+"Code is 27 in the 2026 report (24 under Circular 200; here 24 is interest expense).")
    add(per,"net_profit_total",n(c),Q,6,"Lợi nhuận sau thuế (60=50-51-52)","60",(),col.strip())
json.dump(rows,open(OUT,"w"),ensure_ascii=False,indent=1)
R=json.load(open(OUT)); print(len(R), sum(r["value"] is None for r in R))
D={(r["report"],r["period"],r["item"]):r for r in R}
for k in V:
    g=lambda i:D[k+(i,)]["value"]
    print(k,g("net_revenue")-g("cogs")-g("gross_profit"),g("total_liabilities")+g("equity")-g("total_resources"),g("total_assets")-g("total_resources"))
for r in R: print(r["report"],r["period"],"p%02d"%r["page"],r["code"],r["item"],f'{r["value"]:,}'.replace(",","."),[f'{c["value"]:,}'.replace(",",".") for c in r["components"]])
