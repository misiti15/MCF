"""Educational only — not financial advice. A13 verifier: unevaluated moments, loss before first poll, rows after halt/latch (Offline recompute on Live polls vs Live rows), matched on time too."""
import pandas as pd,glob,numpy as np,collections
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"
t=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(S+"/t2/traced_*.parquet"))]);print(t.columns.tolist(),t.date.min(),t.date.max());print(t.iloc[0].to_dict())
t["date"]=t.date.astype(str).str[:10];t=t[t.emit.astype(bool)]
full=t;t=t[t.date<="2026-12-22"]
g=t[t.setup.str.startswith("GEN-")].copy();g["G"]=g.account=="gen"
print(g.groupby("G").ok.agg(["size",lambda z:(~z.astype(bool)).sum()]));print(g[~g.ok.astype(bool)].groupby(["G","cause"]).size())
s=pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz",comment="#",low_memory=False)
s=s[(s.date>="2026-12-02")&(s.account!="graveyard")].copy();s["sec"]=pd.to_timedelta(s.ts.str[11:19]).dt.total_seconds()
rs=s.groupby(["date","account","setup","symbol"]).sec.apply(list).to_dict()
hr=["daily loss limit","halted","scaled loss limit"]
H=s[s.reason.isin(hr)].groupby(["date","account"]).sec.min().to_dict();L=s[s.reason.fillna("").str.startswith("setup daily loss")].groupby(["date","account","setup"]).sec.min().to_dict()
e=full[full.ok.astype(bool)].copy();c=collections.Counter()
for r in e.itertuples():
    k=(r.date,r.account,r.setup,r.symbol);p=r.poll;st="halt" if p>H.get(k[:2],9e9) else "latch" if p>L.get(k[:3],9e9) else "none"
    G=("gen" if r.account=="gen" else "AH")+("" if r.setup.startswith("GEN-") else " nonGEN");q=rs.get(k,[]);c[G,st,"n"]+=1;c[G,st,"row"]+=bool(q);c[G,st,"timed"]+=any(-90<=x-p<=420 for x in q)
for k in sorted(c):print(k,c[k])
print("--- untimed after latch, A-H non-GEN: is there a not-shortable row that day?")
ns=set(map(tuple,s[s.reason.eq("not shortable/ETB")][["date","account","setup","symbol"]].values));C=collections.Counter()
for r in e.itertuples():
    k=(r.date,r.account,r.setup,r.symbol);p=r.poll
    if p>L.get(k[:3],9e9) and not any(-90<=x-p<=420 for x in rs.get(k,[])):
        C[r.account=="gen",r.setup.startswith("GEN-"),"short" if k in ns else "other"]+=1
        if k not in ns: C["x",r.setup[:30]]+=1
print(C.most_common(12))
