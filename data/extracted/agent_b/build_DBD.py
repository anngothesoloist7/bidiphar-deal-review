import json,os
from pathlib import Path
OUT=Path(__file__).with_name("DBD.json")
n=lambda s:int(s.replace(".",""))
R=[]
NC="Printed in parentheses (cost/outflow); stored as positive."
def add(rep,per,item,page,label,code,v,note="",comps=None):
    c=[{"label":a,"code":b,"page":page,"value":n(x)} for a,b,x in (comps or [])]
    R.append(dict(company="DBD",period=per,item=item,value=sum(k["value"] for k in c) if c else n(v),
      report=rep,page=page,label=label,code=code,unit="VND",components=c,note=note))
def annual(rep,pers,assoc,dep,d):
    for i,p in enumerate(pers):
        g=lambda k:d[k][i]
        a=lambda *x,**k:add(rep,p,*x,**k)
        a("net_revenue",10,"Doanh thu thuần về bán hàng và cung cấp dịch vụ","10",g("rev"))
        a("cogs",10,"Giá vốn hàng bán và dịch vụ cung cấp","11",g("cogs"),NC)
        a("selling_admin_expense",10,"Chi phí bán hàng + Chi phí quản lý doanh nghiệp","25+26",None,"Sum of two lines. "+NC,
          comps=[("Chi phí bán hàng","25",g("sell")),("Chi phí quản lý doanh nghiệp","26",g("adm"))])
        a("profit_before_tax",10,"Tổng lợi nhuận kế toán trước thuế","50",g("pbt"))
        a("net_profit_parent",11,"Lợi nhuận sau thuế của cổ đông công ty mẹ","61",g("npp"),"Own line, on the continuation page of the income statement. No minority interest line is shown.")
        a("cash_and_deposits",8,"Tiền và các khoản tương đương tiền + Đầu tư nắm giữ đến ngày đáo hạn","110+123",None,
          "Sum of two lines. Excludes trading securities (121) of 1.393.300.",
          comps=[("Tiền và các khoản tương đương tiền","110",g("cash")),("Đầu tư nắm giữ đến ngày đáo hạn","123",g("htm"))])
        a("trade_receivables",8,"Phải thu ngắn hạn của khách hàng","131",g("rec"),"Before provision (137).")
        a("inventory",8,"Hàng tồn kho","140",g("inv"),"Net of provision (149).")
        a("total_assets",8,"TỔNG CỘNG TÀI SẢN","270",g("ta"))
        a("trade_payables",9,"Phải trả người bán ngắn hạn","311",g("pay"))
        a("total_debt",9,"Vay ngắn hạn + Vay dài hạn","320+338",None,"Sum of two lines. Labels mention borrowings only, no finance leases.",
          comps=[("Vay ngắn hạn","320",g("std")),("Vay dài hạn","338",g("ltd"))])
        a("equity",9,"VỐN CHỦ SỞ HỮU","400",g("eq"),"Line 400; includes 430 'Nguồn kinh phí và quỹ khác'. No minority interest line is shown.")
        a("depreciation_amortization",12,dep,"02",g("da"))
        a("operating_cash_flow",12,"Lưu chuyển tiền thuần từ hoạt động kinh doanh","20",g("ocf"))
        a("capex",12,"Tiền chi để mua sắm, xây dựng tài sản cố định","21",g("capex"),NC)
        a("gross_profit",10,"Lợi nhuận gộp về bán hàng và cung cấp dịch vụ","20",g("gp"))
        a("share_of_associates",10,assoc,"24",g("assoc"))
        a("net_profit_total",10,"Lợi nhuận thuần sau thuế TNDN","60",g("npt"))
        a("total_liabilities",9,"NỢ PHẢI TRẢ","300",g("tl"))
        a("total_resources",9,"TỔNG CỘNG NGUỒN VỐN","440",g("tr"))
annual("DBD_FY2025",["FY2025","FY2024"],"Phần lãi từ công ty liên kết","Khấu hao và hao mòn tài sản cố định",dict(
 rev=("1.865.379.589.631","1.727.548.387.571"),cogs=("981.000.795.265","894.975.138.716"),
 sell=("418.308.462.079","404.195.096.035"),adm=("139.794.488.425","122.785.668.843"),
 pbt=("346.082.036.380","325.135.524.331"),npp=("291.940.164.606","275.181.949.187"),
 cash=("202.783.644.602","314.198.731.825"),htm=("409.200.000.000","124.419.765.300"),
 rec=("495.347.003.230","504.877.324.434"),inv=("366.109.634.763","505.380.962.218"),
 ta=("2.596.213.715.266","2.264.206.532.716"),pay=("217.824.029.248","160.802.900.081"),
 std=("43.214.775.628","35.913.500.637"),ltd=("132.000.000.000","28.000.000.000"),
 eq=("1.735.978.930.677","1.661.140.815.717"),da=("51.021.340.822","48.112.079.145"),
 ocf=("615.187.352.067","264.730.278.527"),capex=("408.573.235.412","148.745.141.676"),
 gp=("884.378.794.366","832.573.248.855"),assoc=("12.280.174.884","27.063.089.931"),
 npt=("291.940.164.606","275.181.949.187"),tl=("860.234.784.589","603.065.716.999"),
 tr=("2.596.213.715.266","2.264.206.532.716")))
annual("DBD_FY2024",["FY2024","FY2023"],"Phần lãi trong công ty liên kết","Khấu hao và hao mòn",dict(
 rev=("1.727.548.387.571","1.651.769.578.959"),cogs=("894.975.138.716","853.249.521.398"),
 sell=("404.195.096.035","375.562.332.884"),adm=("122.785.668.843","125.976.158.264"),
 pbt=("325.135.524.331","320.086.360.285"),npp=("275.181.949.187","269.054.870.446"),
 cash=("314.198.731.825","87.837.172.191"),htm=("124.419.765.300","221.193.126.650"),
 rec=("504.877.324.434","499.325.523.670"),inv=("505.380.962.218","487.852.855.794"),
 ta=("2.264.206.532.716","1.988.909.304.796"),pay=("160.802.900.081","125.403.585.498"),
 std=("35.913.500.637","35.267.119.497"),ltd=("28.000.000.000","44.000.000.000"),
 eq=("1.661.140.815.717","1.432.841.539.789"),da=("48.112.079.145","45.969.672.283"),
 ocf=("264.730.278.527","282.356.349.505"),capex=("148.745.141.676","133.693.568.807"),
 gp=("832.573.248.855","798.520.057.561"),assoc=("27.063.089.931","28.704.019.669"),
 npt=("275.181.949.187","269.054.870.446"),tl=("603.065.716.999","556.067.765.007"),
 tr=("2.264.206.532.716","1.988.909.304.796")))
for p,col,rev,ass,np in (("9M2026","Lũy kế 9T Năm 2026","1.379.839.391.980","28.663.657.967","253.910.251.894"),
                         ("9M2025","Lũy kế 9T Năm 2025","1.355.280.442.229","3.149.956.573","231.254.791.150")):
    q=lambda *x:add("DBD_Q3_2026",p,*x)
    c=f"Column '{col}'."
    q("net_revenue",6,"Doanh thu thuần về bán hàng và cung cấp dịch vụ (10=01-02)","10",rev,c)
    q("net_profit_parent",6,"Lợi nhuận sau thuế (60=50-51-52)","60",np,c+" No separate line 61 for parent shareholders; profit after tax (60) used because the report shows no minority interest (none in equity, p05, or in the income statement).")
    q("share_of_associates",6,"Phần lãi trong công ty liên kết, liên doanh","27",ass,c+" Code is 27 in this report (24 in the annual reports).")
    q("net_profit_total",6,"Lợi nhuận sau thuế (60=50-51-52)","60",np,c)
os.makedirs(os.path.dirname(OUT),exist_ok=True)
json.dump(R,open(OUT,"w"),ensure_ascii=False,indent=1)
R=json.load(open(OUT)); print(len(R),"rows; nulls",sum(r["value"] is None for r in R))
# checks on printed subtotals (flags only)
fin={"FY2025":(25189164182,14617224889,-3045921659),"FY2024":(13359148358,16928510396,-3950687539),"FY2023":(14239581472,17891582754,-1947224515)}
for rep in("DBD_FY2025","DBD_FY2024"):
  for p in sorted({r["period"] for r in R if r["report"]==rep}):
    v={r["item"]:r["value"] for r in R if r["report"]==rep and r["period"]==p}; f=fin[p]
    print(rep,p,v["net_revenue"]-v["cogs"]==v["gross_profit"],v["total_assets"]==v["total_resources"]==v["total_liabilities"]+v["equity"],
      v["gross_profit"]+f[0]-f[1]+v["share_of_associates"]-v["selling_admin_expense"]+f[2]==v["profit_before_tax"],v["net_profit_total"]==v["net_profit_parent"])
a,b=[{r["item"]:r["value"] for r in R if r["report"]==x and r["period"]=="FY2024"} for x in("DBD_FY2025","DBD_FY2024")]
print("FY2024 same in both:",a==b)
for r in R: print(r["report"],r["period"],"p%d"%r["page"],r["item"],f'{r["value"]:,}'.replace(",","."),[f'{c["value"]:,}'.replace(",",".") for c in r["components"]] or "")
