"""Educational only — not financial advice. A13 verifier: Live status-days, rows after halt / latch, polls."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("blocks_seats.py").read())
print("bench",sum(len(x["rotation"][k] or []) for x in D.values() for k in("benched","away","guests","family_benched")))
ss=ss[(ss.seated==1)&(ss.seat_inferred==0)]
g=ss[ss.setup.str.startswith("GEN-")&(ss.account!="graveyard")&(ss.date>="2026-12-02")].copy(); g["G"]=g.account=="gen"
for hi in("2026-12-22","2026-12-24"):
    q=g[g.date<=hi].copy(); q["sd"]=(q.signals>0)|(q.trades>0)
    q["halt"]=q.sig_halted>0;q["onlyh"]=q.halt&(q.sig_halted==q.signals);q["nosub"]=q.sd&(q.sig_submitted==0);q["nosig_trade"]=(q.trades>0)&(q.signals==0)
    print(hi,q.groupby("G")[["sd","halt","onlyh","nosub","nosig_trade","active"]].sum().assign(n=q.groupby("G").size(),setups=q.groupby("G").setup.nunique(),rows=q.groupby("G").signals.sum(),latch=q.groupby("G").sig_setup_daily_loss.sum()).to_string())
allm=ss[(ss.account!="graveyard")&(ss.date>="2026-12-02")];print("all seats",len(allm),"trade no signal",((allm.trades>0)&(allm.signals==0)).sum())
# halts
s=sg[(sg.date>="2026-12-02")&(sg.account!="graveyard")].copy();s["t"]=pd.to_datetime(s.ts.str[:19]);
h=s[s.reason.isin(["daily loss limit","halted","scaled loss limit"])|s.bucket.eq("halted")]
print(h.groupby(["account","date"]).agg(n=("t","size"),first=("t","min"),setups=("setup","nunique"),r=("reason",lambda z:z.value_counts().to_dict())))
x=s[s.account=="gen"].merge(h[h.account=="gen"].groupby("date").t.min().rename("t0").reset_index(),on="date");x=x[x.t>=x.t0];print("after halt gen",len(x),x.reason.value_counts().to_dict(),x.status.value_counts().to_dict())
sv=s[s.reason.str.contains("shock|scaled",na=False)];print("shock/scaled",sv.groupby(["account","date","reason"]).size())
l=s[s.reason.fillna("").str.startswith("setup daily loss limit")];l0=l.groupby(["account","date","setup"]).t.min().rename("t0").reset_index()
y=s.merge(l0,on=["account","date","setup"]);y=y[y.t>=y.t0];print("latched setup-days",len(l0),"rows",len(y),"latch",y.reason.str.startswith("setup daily").sum(),y.status.value_counts().to_dict(),y[~y.reason.str.startswith("setup daily")].reason.value_counts().head(8).to_dict())
