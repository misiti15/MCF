"""Does the recorded path reproduce Live's own daily-stop fires? No setup result is read. usage: sanity.py <dir>  Educational only - not financial advice."""
import sys, pandas as pd, numpy as np
D=sys.argv[1]; p=pd.read_parquet(f"{D}/paths.parquet"); s=pd.read_parquet(f"{D}/signals.parquet"); x=pd.read_parquet(f"{D}/trades.parquet")
s["t"]=pd.to_datetime(s.ts,utc=True,format="ISO8601"); r=s.reason.fillna("")
NO=r"burst brake|not shortable|split-tape|position mismatch|missed|same setup|owner rule|shorts disabled|halted"
s["reach"]=~r.str.contains(NO); s["stop_row"]=r.str.startswith("setup daily loss")
K=["account","day","strategy"]; f=s[s.stop_row].groupby(K).t.min().rename("fire").reset_index()
f["kind"]=[s[(s.account==a)&(s.day==d)&(s.strategy==k)&s.stop_row].reason.iloc[0] for a,d,k in f[K].values]
p["v"]=p.closed+np.where((p.account!="gen")&(p.date>"2026-12-02"),p.open,0.0)
g={k:v.sort_values("t") for k,v in p.groupby(["account","date","setup"])}
chk={k:np.sort(v.t.values) for k,v in s[s.reach].groupby(["account","day"])}
out=[]
for z in f.itertuples():
    q=g.get((z.account,z.day,z.strategy)); 
    if q is None: out.append((None,None)); continue
    b=q[q.t<=z.fire+pd.Timedelta(seconds=5)]; h=q[q.v<=-2]; out.append((b.v.iloc[-1] if len(b) else None, (h.t.iloc[0]-z.fire).total_seconds() if len(h) else None, b.v.min() if len(b) else None))
f[["v_at","dt_cross","vmin"]]=pd.DataFrame(out).reindex(columns=range(3)).values.astype(float)
print("setup-days with stop rows",len(f),f.kind.value_counts().to_dict()); print(f[["v_at","dt_cross","vmin"]].describe().round(2)); print("path had reached -2 at or before the first stop row:",(f.vmin<=-1.98).mean())
m=p.groupby(["account","date","setup"]).v.min(); print("traded setup-days",x.groupby(["account","date","strategy"]).ngroups,"path min<=-2",(m<=-2).sum(),"min in (-2.5,-1.5]",((m<=-1.5)&(m>-2.5)).sum(), "min in (-2,-1.5]",((m<=-1.5)&(m>-2)).sum())
f.to_csv(f"{D}/fires.csv",index=False); print(f[f.vmin>-1.98][K+["kind","fire","v_at","vmin"]].to_string())
