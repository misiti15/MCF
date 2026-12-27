"""A16 critic: Yardstick / mask coverage of stop refusals and Live SEs. No shifted list. Educational only - not financial advice."""
import pandas as pd,numpy as np,re
S="/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad";D=S+"/data/";A=S+"/wt/research/explorer/2026-12-25-A-signal-funnel/"
s=pd.read_parquet(D+"signals.parquet");x=pd.read_parquet(D+"trades.parquet");p=pd.read_parquet(D+"paths.parquet");q=pd.read_parquet(D+"polls.parquet")
s["r"]=s.reason.fillna("").str.replace(r"[\d.:]+","#",regex=True)
print(s.groupby(["status","r"]).size().to_string())
s["t"]=pd.to_datetime(s.ts,utc=True,format="ISO8601").dt.floor("s")
j=s.merge(q[["account","t","file"]],on=["account","t"],how="left");print("signals matched exactly to a poll",j.file.notna().mean(), "+-2s?")
u=j[j.file.isna()];print(u.groupby("r").size().sort_values().tail(8).to_string());print(u.day.value_counts().head(5).to_string())
qs=q.sort_values("t");m=pd.merge_asof(u.sort_values("t")[["account","t","r"]].assign(ts=lambda d:d.t),qs[["account","t"]].assign(tp=qs.t),on="t",by="account",direction="nearest");print((m.ts-m.tp).dt.total_seconds().describe())
NO=r"^(burst brake|not shortable|split-tape|position mismatch|missed|same setup|shorts disabled|halted|price below minimum|daily loss limit|scaled loss limit|shock-v|before )"
s["reach"]=~s.r.str.contains(NO)&(s.status!="shadow");s["stop"]=s.r.str.startswith("setup daily loss")
o=pd.read_csv(A+"build/opps.csv.gz");y=pd.read_csv(A+"t2_yardstick/yard.csv.gz");k=pd.read_csv(A+"t4_mask/mask.csv.gz")
f=s[s.stop].copy();f["opp_id"]=f.day+"|arena|"+f.strategy+"|"+f.symbol+"|"+np.where(f.side==1,"L","S")
f=f.sort_values("t");f["rep"]=f.duplicated("opp_id")
f=f.merge(o[["opp_id","gate","signal_id","delayed"]],on="opp_id",how="left").merge(y[["opp_id","status"]].rename(columns={"status":"ys"}),on="opp_id",how="left").merge(k[k.kind=="blocked"][["opp_id","masked","masked_plus_state","unknown","later_held","later_halted","later_daily_stop"]],on="opp_id",how="left")
F=f[~f.rep];print("first stop rows",len(F),"opp gate",F.gate.value_counts(dropna=False).to_dict(),"same signal id",(F.signal_id==F.id).mean())
G=F[(F.signal_id==F.id)&(F.gate=="DAILY-STOP")];H=G[~G.day.isin(["2026-12-02","2026-12-15"])];print("usable",len(G),"in 15 sess",len(H),H.ys.value_counts(dropna=False).to_dict());print(H[["masked","masked_plus_state","unknown"]].mean(),H.later_held.value_counts(dropna=False).to_dict(),H.later_halted.value_counts(dropna=False).to_dict(),H.later_daily_stop.value_counts(dropna=False).to_dict())
print("yard status all",y.status.value_counts().to_dict())
# stop days by date, SE feasiblity
stopd=f.drop_duplicates(["account","day","strategy"]);print("stop days",len(stopd),"on 12-02/15",stopd.day.isin(["2026-12-02","2026-12-15"]).sum())
gg=x.groupby(["strategy","date"]).r_lr8.agg(["sum","size"]).reset_index();R=[]
for st,h in gg.groupby("strategy"):
    n=h["size"].sum();d=len(h)
    if n<20 or d<5: continue
    m=h["sum"].sum()/n;se=np.sqrt(d/(d-1)*((h["sum"]-m*h["size"])**2).sum())/n
    b=h.drop(h["sum"].idxmax());mb=b["sum"].sum()/b["size"].sum()
    R.append((st,n,d,se,abs(m)/se,abs(mb)/se,se*.25*n,(stopd.strategy==st).sum()))
R=pd.DataFrame(R,columns="st n d se z zb tol nstop".split());print(R[["n","d","se","z","zb","tol","nstop"]].describe().round(3).to_string());print("|z|<.05,.1,.25",[(R[["z","zb"]].min(axis=1)<c).sum() for c in(.02,.05,.1,.25)],"nstop=0",(R.nstop==0).sum())
# handover: chunk files / gaps
q=q.sort_values(["account","t"]);q["gap"]=q.groupby(["account","date"]).t.diff().dt.total_seconds();print("gaps>200s",(q.gap>200).sum());h=q[q.gap>200];print(pd.Series(h.t.dt.tz_convert("America/New_York").dt.strftime("%H:%M")).str[:4].value_counts().head(12).to_string())
fc=q.groupby(["account","date","file"]).size();print(fc.describe())
