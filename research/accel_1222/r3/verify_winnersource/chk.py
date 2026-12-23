import re,sys,numpy as np,pandas as pd
T=sys.argv[1]; sys.path.insert(0,T); import truth
v=truth.verdicts(); seats=pd.read_csv(T+"/seats.csv")
print(seats.columns.tolist(), seats.account.unique())
C=re.compile(r"-(FD|WB\d+|RQa-\d+)(-|$)")
v["cp"]=v.setup.str.contains(C); v["gen"]=(~v.cp)&(v.family=="GEN")
print(v.verdict.value_counts())
arr=v[v.verdict.isin(["BAD","UNDECIDED","GOOD"])]
for nm,g in arr.groupby(np.where(arr.gen,"GEN",np.where(arr.cp,"COPY","ORIG"))):
    print(nm,len(g),(g.verdict!="BAD").sum(),(g.verdict=="GOOD").sum(), "med active",g.active.median())
# independent recompute of verdict from trades
ss,tr=truth.load(); rec=truth.record(tr); rec["vv"]=truth.verdict_of(rec)
m=v.merge(rec[["setup","vv"]],on="setup",how="left"); print("verdict mismatch", (m.verdict.isin(["BAD","UNDECIDED","GOOD"]) != m.vv.isin(["BAD","UNDECIDED","GOOD"])).sum(), ((m.verdict!=m.vv)&m.vv.notna()).sum())
# E1 censoring: seat-sessions by status
ts=seats[seats.account!="graveyard"].groupby("setup").size(); v["tseat"]=v.setup.map(ts).fillna(0)
v["arr"]=v.verdict.isin(["BAD","UNDECIDED","GOOD"])
for nm,g in v.groupby("gen"):
    print("gen" if nm else "non","setups",len(g),"arrived",g.arr.sum(),"tseat total",g.tseat.sum(),"tseat on unarrived",g[~g.arr].tseat.sum(),
          "first_seat",g.first_seat.min())
# E1 restricted to setups first seated before 11-15 (had time to arrive)
for cut in ["2026-11-01","2026-11-15"]:
    o=v[v.first_seat<cut]
    for nm,g in o.groupby("gen"):
        print(cut,"gen" if nm else "non",len(g),"arr",g.arr.sum(),"nb",(g.verdict.isin(["UNDECIDED","GOOD"])).sum(),"per100 arr",round(100*g.arr.sum()/g.tseat.sum(),2),"nb per100",round(100*g.verdict.isin(["UNDECIDED","GOOD"]).sum()/g.tseat.sum(),3))
# seat-sessions consumed until reps for arrived: per-arrival cost; and trades per seat-session
a=v[v.arr]
print(a.groupby("gen").reps_met_seat_sessions.median())
v["tps"]=v.trades/v.tseat.replace(0,np.nan); print("trades per testing seat-session median", v.groupby("gen").tps.median())
