"""Skeptic (meaning), part 2: ETB common stocks only; ATR-matched control for all pool shorts; cost-free ATR effect. POST HOC. 2-year screen. Educational only."""
import io,contextlib,sys
from pathlib import Path
src=open(Path(__file__).parent/"sk_meaning.py").read().split("# S1 ablation")[0].split("nohi=")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,str(Path(__file__).parent/"sk_meaning.py"),"exec"))
stock=(~etf)&etb
print("stock names",stock.sum(),"| ETF-regex names in 006 trades:")
h=hits["006"];r=P.r("holdtr",h);e=etf[sc[h]]
g=pd.DataFrame(dict(s=P.sym_names[sc[h]],n=nm.to_numpy()[sc[h]],r=r,d=P.days[day[h]]))[e]
print(g.groupby(["s","n"]).r.agg(["size","sum"]).sort_values("sum").to_string())
print(g.groupby("d").r.agg(["size","sum","mean"]).query("size>=3"))
def full(lab,h,g):
    r=P.r(g,h);ok=np.isfinite(r);h,r=h[ok],r[ok];d=day[h];up=P.daytype[d]=="up";va=P.split[h]==1;dd=P.days[d]
    print(f"\n{lab} {g}")
    for n,m in dict(all=up|True,FIT=~va,VALID=va,up=up,upFIT=up&~va,upVALID=up&va,x0407=dd!="2025-04-07",x3=~np.isin(dd,list(MD)),up_x3=up&~np.isin(dd,list(MD)),upFIT_x0407=up&~va&(dd!="2025-04-07"),down=P.daytype[d]=="down",flat=P.daytype[d]=="flat").items(): print("  ",n,f(stats(r[m],d[m])))
    q=pd.Series(r).groupby(dd).agg(["size","sum","mean"]);print("   equal-day mean",round(q["mean"].mean(),3),"green",round((q["sum"]>0).mean(),2),"\n",q.sort_values("size").tail(5).to_string())
h=hits["006"];full("006 ETB STOCKS",h[stock[sc[h]]],"holdtr")
print("\n006 plateau ETB stocks: cells pos overall & up VALID; & also x3 dates")
n1=n2=n3=0
for o_ in (.3,.42,.55):
  for rg in (1.4,1.6,1.8):
    for sp in (.25,.5,.75):
      h=P.first(cond([("spy_fo",">",sp),("or_high_dist_atr",">=",o_),("range_exp",">=",rg)],950,1100,150e6));h=h[stock[sc[h]]]
      r=P.r("holdtr",h);k=np.isfinite(r);h,r=h[k],r[k];d=day[h];up=P.daytype[d]=="up";va=P.split[h]==1;b=np.isin(P.days[d],list(MD))
      z=stats(r,d);n1+=r.mean()>0 and r[up&va].mean()>0;n2+=r[~b].mean()>0;n3+=(r[va].mean()>0)&(r[~va].mean()>0)
      print(o_,rg,sp,f(z),"FIT",round(r[~va].mean(),3),"VAL",round(r[va].mean(),3),"upVAL",round(r[up&va].mean(),3),"x3",f(stats(r[~b],d[~b])))
print("pass",n1,"x3>0",n2,"FIT&VALID>0",n3)
sys.path.insert(0,str(Path(__file__).parent))
I={"S1":(950,1100,S1b[0]) if "S1b" in globals() else (950,1100,SP["S1"][0]),
"S2":(1100,1400,[("spy_fo",">",.25),("ret_since950_atr",">=",.5),("bars_since_hod",">=",3),("ret3","<",0)]),
"S3":(1400,1500,[("spy_fo",">",.25),("fromOpen_atr",">=",1.),("day_vs_prev_range",">=",1.25),("ret3","<",0)]),
"S4":(1030,1400,[("spy_fo",">",.25),("bear_div","==",1),("fromOpen_atr",">=",.5),("rvol_day","<=",1.)])}
print("\n12 configs, ETB stocks only")
for k,(lo,hi,cs) in I.items():
    h=P.first(cond(cs,lo,hi,95e6));h=h[stock[sc[h]]]
    for g in ("t05s1","t1s1","holdtr"):
        r=P.r(g,h);q=np.isfinite(r);d=day[h][q];up=P.daytype[d]=="up";print(k,g,f(stats(r[q],d)),"| up",f(stats(r[q][up],d[up])))
# ATR-binned stock control, all pool shorts
T=pd.read_pickle(SCR/"tmp/p2a_trades.pkl");print(T.columns.tolist() if hasattr(T,"columns") else "")
