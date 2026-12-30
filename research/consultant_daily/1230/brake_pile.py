"""BRAKE-PILE-1230 (consultant daily check-in 2026-12-30; research only, no live change, 1 configuration).
Educational only - not financial advice.
Question: for GEN-261205-04 (Testing E, day-gated SPY < -0.5% short) is the edge in the first 20 lots of a day or also in
the later (pile) lots, and what did the burst brake / the -2R open-R stop skip on its 5 active days?
Live lots: run 1, LR8 R after costs. Skips: the journal's what-if run (SIMULATED), corrected = first signal per
name-day, names traded live that day dropped, 0.05R haircut. A corrected what-if is evidence, not "rule cost us R".
Usage (from a checkout with the mcf-data* refs fetched): python brake_pile.py <code_dir>"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
from mcf.report import c20 as C20
j=C20.read_journals("origin", since="2026-12-05")
t,wi,sg=j["trades"],j["whatif"],j["skipped"]
K="GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short"
x=t[(t.strategy==K)&(t.account!="graveyard")].sort_values("entry_time").copy()
x["ord"]=x.groupby("date").cumcount()
print(x.groupby("date").r.agg(["size","sum","mean"]).round(2))
for lab,m in (("first20",x.ord<20),("after20",x.ord>=20),("first30",x.ord<30),("after30",x.ord>=30)):
    y=x[m]; print(lab,len(y),round(y.r.sum(),2),round(y.r.mean(),3) if len(y) else None, y.groupby("date").r.sum().round(1).to_dict())
s=sg[sg.strategy==K]; print(s.groupby(["day","account","reason"]).size().to_string()[:3000])
w=wi[wi.strategy==K]; print(len(w), w.columns.tolist()); print(w.groupby(w.date.astype(str).str[:10]).r_multiple.agg(["size","sum"]).round(2))
print(s.head(3).to_string()); print(w.head(3)[["symbol","date","signal_time","entry_time","r_multiple","exit_reason"]].to_string())
s=s.copy(); s["grp"]=np.where(s.reason.str.contains("burst"),"burst",np.where(s.reason.str.contains("daily loss"),"latch","other"))
s["k"]=s.symbol+"|"+pd.to_datetime(s.ts,utc=True).dt.floor("5min").astype(str); w=w.copy(); w["k"]=w.symbol+"|"+pd.to_datetime(w.signal_time,utc=True).dt.floor("5min").astype(str); w=w.drop_duplicates(["k","account"])
m=s.merge(w[["k","r_multiple","account"]],on=["k","account"],how="left")
print("matched",m.r_multiple.notna().sum(),"of",len(m))
m=m.sort_values("ts"); live=set(zip(x.date,x.symbol))
m["first"]=~m.duplicated(["day","symbol"]); m["livedup"]=[(d,sy) in live for d,sy in zip(m.day,m.symbol)]
for g,y in m.groupby(["grp","day"]):
    c=y[y["first"]&~y.livedup&y.r_multiple.notna()]
    print(g,"skips",len(y),"raw",round(y.r_multiple.sum(),1),"| corrected n",len(c),"R",round((c.r_multiple-0.05).sum(),1))
